#!/usr/bin/env python3
"""tk_broker.py — async Transkribus broker: submit, walk away, collect later.

Why: the sync MCP path polls with a 60 s client timeout; HTR jobs take
minutes. Three calls produced two client timeouts and one mid-batch 401 while
the jobs finished server-side anyway. This broker journals every submission to
scratch/tk_jobs.jsonl and collects later — including jobs that finished while
nobody was watching (state can sit IN_PROGRESS with FULL content: the 60 s
timeout cuts the final status update; judge transcripts by content).

Reuses the PROVEN machinery in scratch/tk_pipeline.py (S3 upload + doc
registration + session/Bearer auth fallback + the control-tested model ids);
this module adds asynchrony, the journal, orphan reconciliation, and a
credit cap. Zero credits are spent by reconcile/status/collect.

    python tools/tk_broker.py submit scratch/matricula/03168_04_0013R.jpg [--model 579509]
    python tools/tk_broker.py status           # journal rollup
    python tools/tk_broker.py collect          # poll+collect journal jobs (idempotent)
    python tools/tk_broker.py ink <image>...   # ink profile only (no credit)
    python tools/tk_broker.py reconcile        # collect + sweep orphans (docs with
                                               #   transcripts but no local copy)
Credit cap: refuses submits past TK_CREDIT_CAP (default 60) per rolling 24 h.
Ink profile: every submit measures the frame first (blank frame or one-live-page
spread = REFUSED, no credit); the measurement is journaled with the job.
"""

import datetime as dt
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scratch"))
import tk_pipeline  # noqa: E402  (proven upload/auth machinery)

JOURNAL = ROOT / "scratch" / "tk_jobs.jsonl"
RESULTS = ROOT / "scratch" / "tk_results"
CREDIT_CAP = int(os.environ.get("TK_CREDIT_CAP", "60"))
COLID = tk_pipeline.COLID
MIN_COLLECT_LINES = 3      # below this a "transcript" is an empty page shell
MIN_COLLECT_BYTES = 200


def load_journal():
    rows = []
    if JOURNAL.exists():
        for line in JOURNAL.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
    return rows


def save_journal(rows):
    tmp = JOURNAL.with_suffix(".tmp")
    tmp.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                   encoding="utf-8")
    os.replace(tmp, JOURNAL)


def credits_last_24h(rows):
    now = time.time()
    return sum(1 for r in rows
               if now - r.get("submitted_ts", 0) < 86400
               and not r.get("duplicate_of"))


INK_MIN = float(os.environ.get("TK_INK_MIN", "0.03"))        # below: blank frame
INK_LIVE = float(os.environ.get("TK_INK_LIVE", "0.10"))      # a half at/above this is a live page


def ink_profile(img_path):
    """Ink fraction of the frame and of each half (never-rule 8: ink-profile
    BEFORE paying). Calibrated 14 Sep 2026 on scratch/matricula: real pages
    measure 0.16-0.30 overall (lowest live half 0.099); a blank film strip
    measures 0.0002. 'Ink' = pixels darker than 0.6 x the page median on a
    <=900 px grayscale thumbnail, sampled every second row/column."""
    from PIL import Image, ImageOps
    with Image.open(img_path) as im0:
        im = ImageOps.exif_transpose(im0).convert("L")
        im.thumbnail((900, 900))
        w, h = im.size
        px = im.load()
        hist = im.histogram()
        total, cum, med = w * h, 0, 0
        for i, c in enumerate(hist):
            cum += c
            if cum >= total / 2:
                med = i
                break
        thr = int(med * 0.6)

        def frac(x0, x1):
            n = d = 0
            for y in range(0, h, 2):
                for x in range(x0, x1, 2):
                    n += 1
                    if px[x, y] < thr:
                        d += 1
            return round(d / max(n, 1), 4)
        return {"ink_fraction": frac(0, w), "ink_left": frac(0, w // 2),
                "ink_right": frac(w // 2, w), "ink_median": med,
                "ink_checked_ts": dt.datetime.now().isoformat(timespec="seconds")}


def ink_verdict(prof, allow_blank_half=False):
    """(ok, reason). Refuses blank frames and one-live-page spreads."""
    if prof["ink_fraction"] < INK_MIN:
        return False, (f"blank frame: ink fraction {prof['ink_fraction']:.4f} < "
                       f"{INK_MIN} (no credit spent)")
    lo, hi = sorted((prof["ink_left"], prof["ink_right"]))
    if lo < INK_MIN and hi >= INK_LIVE and not allow_blank_half:
        side = "right" if prof["ink_right"] < prof["ink_left"] else "left"
        return False, (f"one-live-page spread: {side} half ink {lo:.4f} < {INK_MIN} "
                       f"while the other half is {hi:.4f} - crop the live half first "
                       f"(or --allow-blank-half); no credit spent")
    return True, (f"ink ok: {prof['ink_fraction']:.4f} "
                  f"(L {prof['ink_left']:.4f} / R {prof['ink_right']:.4f})")


def safe_stem(title):
    s = re.sub(r"\.(jpg|jpeg|png)$", "", str(title), flags=re.I)
    s = re.sub(r"[^A-Za-z0-9_.,-]+", "_", s)
    return s.strip("_") or "untitled"


TERMINAL_MIN = float(os.environ.get("TK_TERMINAL_MIN", "12"))


def doc_state(doc_id):
    """(state, transcript_url) for page 1 of a doc, or (None, None).

    Kept for callers that only want the coarse pair; collect_doc now uses
    doc_transcript() instead, which can tell RUNNING from EMPTY."""
    ts = doc_transcript(doc_id)
    return ts.get("status"), ts.get("url")


def doc_transcript(doc_id, model=None):
    """The HTR transcript row for page 1: status, url, nrOfLines, toolName.

    17 Sep 2026, MEASURED, and this is the fix for a silent data-loss bug:
    Transkribus leaves `status` at IN_PROGRESS even on a FINISHED job (the
    docstring at the top of this file already knew that). The field that
    actually moves is nrOfLines - 0 while the job runs, >0 the moment it
    finishes. A freshly registered doc also carries a second, older
    transcript with status NEW and no toolName, and taking transcripts[0]
    blindly could pick either one.

    So: prefer the transcript whose toolName names the HTR model, else the
    newest by timestamp."""
    st, b = tk_pipeline._req(
        "GET", f"{tk_pipeline.API}/collections/{COLID}/{doc_id}/fulldoc",
        {**tk_pipeline.auth_headers(), "Accept": "application/json"})
    fd = json.loads(b)
    page = fd["pageList"]["pages"][0]
    rows = list(page.get("tsList", {}).get("transcripts") or [])
    if not rows:
        return {}
    htr = [t for t in rows if (t.get("toolName") or "")]
    if model:
        named = [t for t in htr if f"Model: {model}" in (t.get("toolName") or "")]
        if named:
            htr = named
    pick = max(htr or rows, key=lambda t: t.get("timestamp") or 0)
    return pick


def collect_doc(row):
    """Pull the transcript for a journaled job. Returns (ok, note).

    ok=True means the row is DONE and may be closed. ok=False means LEAVE IT
    OPEN - it is still running. Returning True on a job that had not finished
    is what silently closed 13 paid jobs on 17 Sep 2026: the transcript XML of
    an unfinished job has no <TextLine>, which the old code read as 'blank
    page'. Paid-for text that arrived two minutes later could never be
    collected, because the journal already said collected."""
    ts = doc_transcript(row["docId"], row.get("model"))
    url, status = ts.get("url"), ts.get("status")
    nlines = ts.get("nrOfLines")
    age_min = (time.time() - row.get("submitted_ts", 0)) / 60 \
        if row.get("submitted_ts") else 1e9
    if not url:
        return False, f"status={status} no transcript url yet"
    if not nlines:
        # nrOfLines == 0: either still recognizing, or a genuinely blank page.
        # Time is the only thing that separates them, so NEVER close on the
        # first look. Reconcile passes rows with no submitted_ts (age=inf), so
        # a true orphan sweep still terminates.
        if age_min < TERMINAL_MIN:
            return False, (f"still running (nrOfLines=0, {age_min:.1f}m old, "
                           f"terminal at {TERMINAL_MIN:.0f}m) - NOT closed")
        return (True, f"terminal-empty (nrOfLines=0 after {age_min:.0f}m - "
                      f"blank page, do not re-pay)")
    st, xml = tk_pipeline._req("GET", url, tk_pipeline.auth_headers())
    if b"<TextLine" not in xml:
        if age_min < TERMINAL_MIN:
            return False, (f"still running (nrOfLines={nlines} but XML has no "
                           f"TextLine yet, {age_min:.1f}m old) - NOT closed")
        return (True, "terminal-empty (blank page — do not re-pay)")
    state = status
    root = ET.fromstring(xml)
    fixed = []
    for tl in root.iter():
        if tl.tag.endswith("TextLine"):
            for u in tl.iter():
                if u.tag.endswith("Unicode") and u.text:
                    fixed.append(u.text.strip())
                    break
    stem = safe_stem(row["title"])
    txt_p = RESULTS / f"{stem}.txt"
    xml_p = RESULTS / f"{stem}.page.xml"
    RESULTS.mkdir(exist_ok=True)
    txt_p.write_text("\n".join(fixed), encoding="utf-8")
    xml_p.write_text(xml.decode("utf-8", "replace"), encoding="utf-8")
    return True, f"collected {len(fixed)} lines -> {txt_p.name} (state={state})"


def cmd_submit(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--model", type=int, default=tk_pipeline.MODEL)
    ap.add_argument("--title", default=None)
    ap.add_argument("--allow-blank-half", action="store_true",
                    help="accept a spread whose one half is blank (ink profile still journaled)")
    a = ap.parse_args(argv)
    img = Path(a.image)
    if not img.exists():
        print(f"REFUSED: no such image {img}"); return 2
    rows = load_journal()
    if any(r.get("image") == str(img) and not r.get("collected") for r in rows):
        print(f"REFUSED: {img.name} already has an uncollected job in the journal "
              f"(run collect/reconcile first — never pay twice)"); return 2
    spent = credits_last_24h(rows)
    if spent >= CREDIT_CAP:
        print(f"REFUSED: credit cap — {spent} submits in the last 24h "
              f"(TK_CREDIT_CAP={CREDIT_CAP}). Reconcile what exists first."); return 2

    title = a.title or img.stem
    import urllib.parse
    import uuid
    from PIL import Image
    with Image.open(img) as im:
        if im.height < 400:
            print(f"REFUSED: {img.name} is {im.width}x{im.height}px — film strip, "
                  f"not a page (dimension proof, no credit spent)"); return 2
    # never-rule 8: ink-profile FIRST, before any upload or credit
    prof = ink_profile(img)
    ok, why = ink_verdict(prof, allow_blank_half=a.allow_blank_half)
    if not ok:
        print(f"REFUSED: {img.name} {why}"); return 2
    print(f"ink profile {img.name}: {why}")
    print(f"uploading {img.name} (model {a.model}) ...")
    # register the doc WITHOUT waiting for recognition: uploads/s3 starts the
    # job server-side; we capture the docId and return immediately.
    name = img.name
    key = "578865-" + str(int(time.time() * 1000)) + "/" + name
    q = urllib.parse.urlencode({"filename": key, "type": "image/jpeg",
                                "metadata[name]": key, "metadata[type]": "image/jpeg"})
    st, b = tk_pipeline._req(
        "GET", "https://api-upload.transkribus.org/s3/params?" + q,
        tk_pipeline.auth_headers())
    spec = json.loads(b)
    boundary = "----zk" + uuid.uuid4().hex
    parts = [("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
              % (boundary, k, v)).encode() for k, v in spec["fields"].items()]
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"file\"; "
                  "filename=\"%s\"\r\nContent-Type: image/jpeg\r\n\r\n"
                  % (boundary, name)).encode())
    parts.append(img.read_bytes())
    parts.append(("\r\n--%s--\r\n" % boundary).encode())
    st, b = tk_pipeline._req(
        "POST", spec["url"],
        {"Content-Type": "multipart/form-data; boundary=" + boundary,
         "User-Agent": tk_pipeline.UA}, b"".join(parts))
    etag = (re.search(rb'<ETag>"?([^<"]*)"?', b) or [b"", b""])[1].decode()
    reg = json.dumps({
        "md": {"mainColId": COLID, "title": title},
        "pageList": {"pages": [{"fileName": key, "ETag": '"%s"' % etag, "pageNr": 1}]},
        "recognitionStartParameters": {"colId": COLID, "modelId": a.model},
    }).encode()
    st, b = tk_pipeline._req(
        "POST", f"{tk_pipeline.API}/uploads/s3?collId={COLID}",
        {**tk_pipeline.auth_headers(), "Content-Type": "application/json",
         "Accept": "application/json"}, reg)
    doc_id = json.loads(b)[0]["docId"]
    rows.append({"ts": dt.datetime.now().isoformat(timespec="seconds"),
                 "submitted_ts": time.time(), "image": str(img), "title": title,
                 "docId": doc_id, "model": a.model, "collected": None, **prof})
    save_journal(rows)
    print(f"SUBMITTED docId={doc_id} title={title!r} "
          f"(credits last 24h: {spent + 1}/{CREDIT_CAP}). "
          f"Collect later: python tools/tk_broker.py collect")
    return 0


def cmd_status(_):
    rows = load_journal()
    if not rows:
        print("journal empty (no jobs submitted via broker)"); return 0
    uncollected = [r for r in rows if not r.get("collected")]
    print(f"{len(rows)} job(s): {len(rows) - len(uncollected)} collected, "
          f"{len(uncollected)} open; {credits_last_24h(rows)} credits in last 24h "
          f"(cap {CREDIT_CAP})")
    for r in uncollected[-15:]:
        age_min = (time.time() - r.get("submitted_ts", 0)) / 60
        print(f"  docId={r.get('docId')} {r.get('title', '')[:40]!r} "
              f"submitted {age_min:.0f}m ago model={r.get('model')}")
    return 0


def cmd_collect(_):
    rows = load_journal()
    changed = False
    for r in rows:
        if r.get("collected"):
            continue
        try:
            ok, note = collect_doc(r)
        except Exception as e:
            print(f"  docId={r.get('docId')}: ERROR {e!r}"[:200])
            continue
        print(f"  docId={r.get('docId')} {r.get('title', '')[:40]!r}: {note}")
        if ok:
            r["collected"] = dt.datetime.now().isoformat(timespec="seconds")
            changed = True
    if changed:
        save_journal(rows)
    return 0


def _remint():
    """Password-grant re-mint (proven pattern, scratch/prep_de/mint_token.py).
    The 300 s access token dies mid-sweep on large collections — the exact
    failure that orphaned transcripts server-side before this broker existed."""
    sys.path.insert(0, str(ROOT / "scratch" / "prep_de"))
    import mint_token
    mint_token.mint()


def _collect_with_remint(row):
    """collect_doc with one re-mint-and-retry on 401 (token expiry)."""
    try:
        return collect_doc(row)
    except Exception as e:
        if "401" in repr(e):
            _remint()
            return collect_doc(row)
        raise


def cmd_reconcile(_):
    """1) collect journal jobs; 2) sweep orphans: collection docs whose title
    matches our frame-id pattern with a real transcript but no local copy."""
    cmd_collect([])
    print("orphan sweep: collection docs with transcripts but no local copy ...")
    _remint()  # start the sweep on a fresh token (300 s life)
    st, b = tk_pipeline._req(
        "GET", f"{tk_pipeline.API}/collections/{COLID}/list",
        {**tk_pipeline.auth_headers(), "Accept": "application/json"})
    docs = json.loads(b)
    frame_re = re.compile(r"^\d{5}_\d{2}_\d{4}", re.I)
    pulled = 0
    for i, d in enumerate(docs):
        title = str(d.get("title", ""))
        if not frame_re.match(title):
            continue
        stem = safe_stem(title)
        if (RESULTS / f"{stem}.txt").exists():
            continue
        if i and i % 40 == 0:
            _remint()  # proactive: never let the sweep outrun the token
        try:
            ok, note = _collect_with_remint({"docId": d["docId"], "title": title})
        except Exception as e:
            print(f"  docId={d['docId']} {title!r}: ERROR {e!r}"[:200])
            continue
        if ok and "collected" in note:
            print(f"  ORPHAN RECOVERED docId={d['docId']} {title!r}: {note}")
            pulled += 1
        elif ok:
            print(f"  docId={d['docId']} {title!r}: {note} (nothing to pull)")
    print(f"reconcile done: {pulled} orphan transcript(s) recovered (0 credits spent)")
    return 0


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "submit":
        return cmd_submit(sys.argv[2:])
    if cmd == "status":
        return cmd_status(sys.argv[2:])
    if cmd == "collect":
        return cmd_collect(sys.argv[2:])
    if cmd == "reconcile":
        return cmd_reconcile(sys.argv[2:])
    if cmd == "ink":
        for pth in sys.argv[2:]:
            prof = ink_profile(pth)
            ok, why = ink_verdict(prof)
            print(f"{'OK     ' if ok else 'REFUSE '} {pth}: {why}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
