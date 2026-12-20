#!/usr/bin/env python3
"""run_audition.py -- audition the Transkribus lane as a candidate SECOND FAMILY.

Derek's order, 17 Sep 2026:

    "Audition the Transkribus lane as a candidate SECOND FAMILY. Run all 12
     control cards (upscale any that fail the 400px minimum) plus the step-1
     band through tk_broker with BOTH Text Titan II (579509) and German Kurrent
     (27457), re-run 2 cards to confirm determinism, score everything with
     reading_engine._agrees against the certify expects, and report pass/fail
     per model with the actual reads and the credits spent. The cards are
     German/Latin church language -- this audition covers both. Evidence only:
     nothing registers, no policy changes."

WHAT THIS IS AND IS NOT
  * EVIDENCE ONLY. This script never touches record/, never calls queue_ledger,
    never edits policy.json, never runs certify. It writes only under
    scratch/tk_audition/ (plus the broker's own journal and tk_results).
  * Every credit is spent through tools/tk_broker.py AS A SUBPROCESS -- never a
    re-implementation. That keeps the never-rule-8 machinery in force on every
    single submit: ink profile before payment, the <400px dimension proof, the
    uncollected-duplicate refusal, and the rolling-24h credit cap.
  * Scoring is reading_engine._agrees ITSELF against the expects in
    scratch/prep_de/certify_steps.json -- the same comparator and the same
    expects that decide OK vs VOID for a Claude reader. The 16 Sep tryout
    scored itself with a local imitation of that comparator and its numbers did
    not reproduce; that mistake is not repeated here.

WHAT THE NUMBER CANNOT TELL YOU, said up front:
  Only 2 of the 12 cards were cut to the ink-only standard 22.15(a) requires
  ("expect assigned from the ink with no transcript consulted"). The other 10
  carry expects that make_control stamped in FROM A TRANSKRIBUS READING. Scoring
  Transkribus against those 10 is scoring a model against ITS OWN FAMILY'S
  earlier guess -- circular, and biased in this lane's favour in a way it was
  not biased in Qwen's. The two pools are therefore reported SEPARATELY and are
  never averaged into one headline. n=2 is a smoke test, not a calibration.

usage:
    python scratch/tk_audition/run_audition.py stage     # build images, 0 credits
    python scratch/tk_audition/run_audition.py plan      # show the spend plan
    python scratch/tk_audition/run_audition.py submit --model 579509 --run 1
    python scratch/tk_audition/run_audition.py wait      # poll + collect, 0 credits
    python scratch/tk_audition/run_audition.py score     # 0 credits
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scratch"))
sys.path.insert(0, str(ROOT / "scratch" / "prep_de"))

import reading_engine as RE            # noqa: E402  the project's OWN comparator
import tk_broker                       # noqa: E402  journal reader only; spend is subprocess

HERE = Path(__file__).resolve().parent
STAGED = HERE / "staged"
OUT = HERE / "out"
STEPS = ROOT / "scratch" / "prep_de" / "certify_steps.json"
CROPS = ROOT / "scratch" / "mcp_crops"
RESULTS = ROOT / "scratch" / "tk_results"
MANIFEST = HERE / "manifest.json"

TITAN = 579509        # Text Titan II            (tk_pipeline.MODEL)
KURRENT = 27457       # German Kurrent / PyLaia  (tk_pipeline.KURRENT_SPEC)
MODELS = {TITAN: "Text Titan II", KURRENT: "German Kurrent (27457)"}

MIN_H = 400           # tk_broker's dimension proof: height < 400 is refused
INK_ONLY_FROM = "20260914"   # 22.15(a) landed 14 Sep; earlier expects are machine-stamped

# PRE-REGISTERED before any result was seen (recorded here so the choice cannot
# be read as outcome-selection): the determinism re-run uses the two ink-only
# cards, the only two whose expects meet 22.15(a). Chosen for pedigree, not for
# how either model happened to score.
DETERMINISM_PREREG = ["ctrl_20260914_194511_00", "ctrl_20260915_013810_00"]

# ADDED AFTER RUN 1, and the reason is stated so the choice cannot be mistaken
# for quiet outcome-shopping: BOTH pre-registered cards returned ZERO TEXT LINES
# from both models, so "did the two runs agree?" is VACUOUS on them - two empty
# results are trivially identical and measure nothing. Determinism is only
# defined where there is output to be determinate about. These are the only two
# cards that produced more than one line for both models in run 1, so they are
# the only cards on which the question can be asked at all. The pre-registered
# pair is STILL run and still reported; it is not replaced.
DETERMINISM_MEASURABLE = ["ctrl_20260913_220944_04", "ctrl_20260913_220944_02"]
DETERMINISM_CARDS = DETERMINISM_PREREG + DETERMINISM_MEASURABLE

TITLE_PREFIX = "tkaud"

# MEASURED 17 Sep 2026, not assumed -- read out of the <Creator> line of every
# source PAGE XML in scratch/tk_results:
#   216_folio97_1777   model_id=579509
#   03168_03_0009R     model_id=579509
#   03168_03_0019L     model_id=579509
#   03161_03_0018      model_id=579509
# All ten transcript-derived expects were stamped in by make_control FROM A
# TEXT TITAN II READING -- 579509, THE EXACT MODEL BEING AUDITIONED. So on those
# ten cards Titan is being scored against its own earlier answer. A high Titan
# score there measures SELF-CONSISTENCY, not accuracy, and in the head-to-head it
# is a systematic handicap against 27457, which is being asked to reproduce a
# rival's output. This is why the ink-only pool is the only honest headline for
# Titan, and why the transcript-derived pool must never be quoted as a win for it.
EXPECT_PROVENANCE = {
    "transcript-derived": "stamped by make_control from a Text Titan II (579509) "
                          "reading of the source frame -- CIRCULAR for Titan, "
                          "ADVERSE for 27457",
    "ink-only": "named by eye from the ink with the transcript closed (22.15a)",
}


def sha1(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


def card_date(card: str) -> str:
    parts = card.split("_")
    return parts[1] if len(parts) > 1 else ""


def title_for(item_id: str, model: int, run: int) -> str:
    # '-' is the field separator: it survives tk_broker.safe_stem() and no item
    # id contains one (card ids are ctrl_<date>_<time>_<nn>).
    return f"{TITLE_PREFIX}-{item_id}-m{model}-r{run}"


def parse_title(t: str):
    if not t.startswith(TITLE_PREFIX + "-"):
        return None
    parts = t.split("-")
    if len(parts) != 4:
        return None
    _, item, m, r = parts
    if not (m.startswith("m") and r.startswith("r")):
        return None
    try:
        return {"item": item, "model": int(m[1:]), "run": int(r[1:])}
    except ValueError:
        return None


# ----------------------------------------------------------------- stage

def stage():
    """Build every image that will be paid for. 0 credits. Idempotent."""
    from PIL import Image
    STAGED.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    steps = json.loads(STEPS.read_text(encoding="utf-8"))

    items = []
    for step in sorted(steps):
        for c in steps[step].get("controls", []):
            src = CROPS / (c["card"] + ".jpg")
            if not src.exists():
                continue
            with Image.open(src) as im:
                w, h = im.size
            dest = STAGED / (c["card"] + ".jpg")
            factor = 1
            if h < MIN_H:
                # Derek's order: "upscale any that fail the 400px minimum".
                # ONE uniform integer factor for every short card, so the four
                # are treated identically and the upscale cannot be confused
                # with a per-card tuning. 2x clears 400 for all four
                # (tallest shortfall is 219px -> 438px).
                factor = 2
                with Image.open(src) as im:
                    im = im.convert("RGB").resize((w * factor, h * factor),
                                                  Image.LANCZOS)
                    im.save(dest, quality=95)
            else:
                dest.write_bytes(src.read_bytes())
            with Image.open(dest) as im:
                dw, dh = im.size
            items.append({
                "id": c["card"], "kind": "card", "step": step,
                "expect": c["expect"],
                "pool": ("ink-only" if card_date(c["card"]) >= INK_ONLY_FROM
                         else "transcript-derived"),
                "src": str(src.relative_to(ROOT)),
                "staged": str(dest.relative_to(ROOT)),
                "src_px": [w, h], "staged_px": [dw, dh],
                "upscale": factor, "sha1": sha1(dest),
            })

    # ---- the step-1 band, rendered from the step's OWN spec (region+pad+scale)
    s1 = steps["1"]
    band_spec = {"image": str(ROOT / s1["frame"]), "region": list(s1["region"]),
                 "pad": s1.get("pad", 0), "scale": s1.get("scale", 4)}
    band = STAGED / "step1_band_scale4.jpg"
    RE.fetch_crop(dict(band_spec), str(band))
    with Image.open(band) as im:
        bw, bh = im.size
    items.append({
        "id": "step1band", "kind": "band", "step": "1", "expect": None,
        "pool": "target (no expect exists -- _agrees cannot score it)",
        "src": s1["frame"], "staged": str(band.relative_to(ROOT)),
        "src_px": None, "staged_px": [bw, bh], "upscale": s1.get("scale", 4),
        "sha1": sha1(band),
        "note": "the certify step-1 artifact itself: region %s, pad %s, scale %s"
                % (s1["region"], s1.get("pad"), s1.get("scale")),
    })

    # ---- the same band at scale 2, as a RESOLUTION DIAGNOSTIC.
    # Reason it exists: HTR line models are trained on page-resolution scans,
    # so a 4x magnified band could fail for a resolution reason rather than a
    # reading reason. Without this, "the lane cannot read the band" would be
    # unattributable. NOT native scale: the band is natively 980x245 and 245px
    # fails tk_broker's own <400px dimension proof, so the guard -- not a
    # preference -- sets scale 2 (1960x490) as the lowest testable resolution.
    # Labelled DIAGNOSTIC everywhere; it is not the certify artifact and is
    # never reported as if it were.
    band1 = STAGED / "step1_band_scale2.jpg"
    RE.fetch_crop({**band_spec, "scale": 2}, str(band1))
    with Image.open(band1) as im:
        nw, nh = im.size
    items.append({
        "id": "step1bandscale2", "kind": "band-diagnostic", "step": "1",
        "expect": None, "pool": "target (diagnostic, no expect)",
        "src": s1["frame"], "staged": str(band1.relative_to(ROOT)),
        "src_px": None, "staged_px": [nw, nh], "upscale": 2, "sha1": sha1(band1),
        "note": "same region/pad at scale 2 -- resolution control only; native "
                "245px would be refused by the broker's dimension proof",
    })

    MANIFEST.write_text(json.dumps({"items": items}, indent=1, ensure_ascii=False),
                        encoding="utf-8")
    print(f"staged {len(items)} item(s) -> {STAGED}")
    for it in items:
        up = f"upscaled x{it['upscale']}" if it["upscale"] != 1 else "as cut"
        print(f"  {it['id']:<26} {str(it['staged_px']):<12} {up:<13} "
              f"expect {str(it['expect']):<12} [{it['pool'].split(' ')[0]}]")
    return 0


def load_manifest():
    if not MANIFEST.exists():
        print("REFUSE: no manifest -- run `stage` first."); sys.exit(2)
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["items"]


def items_for(scope):
    items = load_manifest()
    if scope == "all":
        return items
    if scope == "cards":
        return [i for i in items if i["kind"] == "card"]
    if scope == "bands":
        return [i for i in items if i["kind"].startswith("band")]
    if scope == "determinism":
        return [i for i in items if i["id"] in DETERMINISM_CARDS]
    print(f"REFUSE: unknown scope {scope!r}"); sys.exit(2)


# ----------------------------------------------------------------- plan

def plan():
    items = load_manifest()
    cards = [i for i in items if i["kind"] == "card"]
    bands = [i for i in items if i["kind"].startswith("band")]
    det = [i for i in items if i["id"] in DETERMINISM_CARDS]
    per_model = len(cards) + len(bands) + len(det)
    total = per_model * len(MODELS)
    rows = tk_broker.load_journal()
    spent = tk_broker.credits_last_24h(rows)
    print(f"spend plan: {len(cards)} cards + {len(bands)} band(s) + {len(det)} "
          f"determinism re-run(s) = {per_model} submits per model")
    print(f"  x {len(MODELS)} models = {total} credits")
    print(f"  broker journal: {spent} credit(s) already spent in the last 24h, "
          f"cap {tk_broker.CREDIT_CAP}")
    print(f"  after this audition: {spent + total}/{tk_broker.CREDIT_CAP}")
    if spent + total > tk_broker.CREDIT_CAP:
        print("  *** WOULD BREACH THE CAP -- the broker will refuse mid-run. ***")
        return 1
    return 0


# ----------------------------------------------------------------- submit

def submit(scope, model, run, dry, only=None):
    items = items_for(scope)
    if only:
        items = [i for i in items if i["id"] in set(only)]
        if not items:
            print(f"REFUSE: --only {only} matched nothing in scope {scope!r}")
            return 2
    rows = tk_broker.load_journal()
    already = {r.get("title") for r in rows}
    todo = []
    for it in items:
        t = title_for(it["id"], model, run)
        if t in already:
            print(f"  skip {it['id']}: title {t} is already in the journal "
                  f"(never pay twice for the same cell)")
            continue
        todo.append((it, t))
    print(f"submit scope={scope} model={model} ({MODELS.get(model,'?')}) run={run}: "
          f"{len(todo)} submit(s)")
    if dry:
        for it, t in todo:
            print(f"  DRY {it['staged']}  --title {t}")
        return 0
    ok = fail = recovered = 0
    for it, t in todo:
        # A minted Transkribus key lives ~300 s. A 14-item batch outruns that,
        # and tk_broker.submit has NO re-mint on its own path -- the first probe
        # died on exactly this (HTTP 401 at the s3/params call). Mint per submit:
        # it is free, and a token that dies mid-upload is the failure that
        # orphaned transcripts server-side before the broker existed.
        mint()
        cmd = [sys.executable, str(ROOT / "tools" / "tk_broker.py"), "submit",
               str(ROOT / it["staged"]), "--model", str(model), "--title", t]
        p = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", cwd=str(ROOT))
        tail = (p.stdout or "").strip().splitlines()
        print(f"  {it['id']:<26} rc={p.returncode} "
              f"{tail[-1][:110] if tail else (p.stderr or '').strip()[:110]}")
        if p.returncode == 0:
            ok += 1
        else:
            # THE DANGEROUS CASE: the upload + registration can succeed
            # server-side and the process still die before the journal row is
            # written (a 401 on the response leg, a parse error). That is a
            # SPENT CREDIT WITH NO RECORD, and a naive retry pays twice. So ask
            # the server whether the doc exists before doing anything else.
            doc = find_doc_by_title(t)
            if doc:
                adopt_orphan(doc, t, it, model)
                recovered += 1
                print(f"      RECOVERED: the submit failed locally but docId="
                      f"{doc['docId']} EXISTS server-side -- journalled as spent, "
                      f"NOT resubmitted")
            else:
                fail += 1
                print(f"      no server-side doc with that title -- no credit "
                      f"spent; safe to retry this one")
        time.sleep(1.5)   # human-paced; never hammer the upload endpoint
    print(f"submitted {ok} ok, {recovered} recovered, {fail} refused/failed")
    return 0 if fail == 0 else 1


def find_doc_by_title(title):
    """Server-side existence check for a title. 0 credits."""
    import tk_pipeline
    for attempt in range(2):
        try:
            st, b = tk_pipeline._req(
                "GET", f"{tk_pipeline.API}/collections/{tk_pipeline.COLID}/list",
                {**tk_pipeline.auth_headers(), "Accept": "application/json"})
            for d in json.loads(b):
                if str(d.get("title", "")) == title:
                    return d
            return None
        except Exception as e:
            if "401" in repr(e) and attempt == 0:
                mint(); continue
            print(f"      (orphan check failed: {e!r})"[:160])
            return None
    return None


def adopt_orphan(doc, title, it, model):
    """Journal a spend that happened server-side but never reached the journal.
    Written in the broker's own schema so `tk_broker.py collect` picks it up."""
    rows = tk_broker.load_journal()
    if any(r.get("title") == title for r in rows):
        return
    prof = tk_broker.ink_profile(ROOT / it["staged"])
    rows.append({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                 "submitted_ts": time.time(),
                 "image": str(ROOT / it["staged"]), "title": title,
                 "docId": doc["docId"], "model": model, "collected": None,
                 "recovered_by": "scratch/tk_audition/run_audition.py "
                                 "(submit failed locally, doc existed server-side)",
                 **prof})
    tk_broker.save_journal(rows)


# ----------------------------------------------------------------- wait

def mint():
    try:
        import mint_token
        mint_token.mint()
        return True
    except Exception as e:
        print(f"  (mint failed: {e!r})"[:160])
        return False


def open_audition_rows():
    return [r for r in tk_broker.load_journal()
            if parse_title(r.get("title", "")) and not r.get("collected")]


def reopen():
    """Re-open audition rows that were closed WITHOUT a transcript on disk.

    17 Sep 2026: tk_broker.collect_doc used to return ok=True ('terminal-empty')
    for a job that simply had not finished yet, so 13 PAID jobs were marked
    collected ~30 s after submit and their text became uncollectable. The broker
    is fixed (nrOfLines + a terminal age). This re-opens the rows it already
    damaged. It spends NOTHING and never resubmits: same docIds, same credits."""
    rows = tk_broker.load_journal()
    n = 0
    for r in rows:
        meta = parse_title(r.get("title", ""))
        if not meta or not r.get("collected"):
            continue
        stem = tk_broker.safe_stem(r["title"])
        if (RESULTS / f"{stem}.txt").exists():
            continue
        r["collected"] = None
        r["reopened"] = ("closed empty by the pre-fix collect_doc before the "
                         "HTR job finished; no credit respent")
        n += 1
    if n:
        tk_broker.save_journal(rows)
    print(f"re-opened {n} audition row(s) that were closed with no transcript "
          f"on disk (0 credits)")
    return 0


def wait(max_min, every):
    """Poll + collect through the broker. 0 credits (collect never pays)."""
    deadline = time.time() + max_min * 60
    first = True
    while True:
        openrows = open_audition_rows()
        if not openrows:
            print("all audition jobs collected.")
            return 0
        if first:
            # NEVER collect on the first look. An HTR job needs ~60-90 s; a
            # collect at t+30 s is what let the pre-fix broker close 13 paid
            # jobs as 'terminal-empty'. The broker now refuses to close early
            # on its own, but a pointless round trip is still a round trip.
            first = False
            print(f"[{time.strftime('%H:%M:%S')}] {len(openrows)} open; "
                  f"letting HTR run {every:.0f}s before the first collect ...")
            time.sleep(every)
            continue
        print(f"[{time.strftime('%H:%M:%S')}] {len(openrows)} open; collecting ...")
        mint()   # a 300 s token dies mid-sweep; start every round fresh
        p = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "tk_broker.py"), "collect"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(ROOT))
        for line in (p.stdout or "").splitlines():
            if line.strip():
                print("   " + line.strip()[:160])
        still = open_audition_rows()
        if not still:
            print("all audition jobs collected.")
            return 0
        if time.time() > deadline:
            print(f"TIMEOUT: {len(still)} job(s) still open after {max_min} min:")
            for r in still:
                print(f"   docId={r['docId']} {r['title']}")
            return 1
        time.sleep(every)


# ----------------------------------------------------------------- score

def read_lines(title):
    """(lines, status) for a collected job.

    MEASURED, not assumed: tk_broker.collect_doc writes NO .txt at all when the
    page produced zero TextLines -- it returns 'terminal-empty' and writes
    nothing. So on this lane a missing file IS the zero-line outcome, and the
    status name has to say that rather than implying a lost job. A lost job is a
    different thing and is detected separately, by the open-row check in
    score()."""
    stem = tk_broker.safe_stem(title)
    p = RESULTS / f"{stem}.txt"
    if not p.exists():
        return [], "NO-LINES (layout analysis produced zero TextLines)"
    raw = p.read_text(encoding="utf-8")
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if not lines:
        return [], "NO-LINES (transcript file empty)"
    return lines, "ok"


def transcript_model_id(title):
    """The model_id Transkribus itself recorded in the PAGE XML <Creator> line.

    The audition's per-model verdict must not rest on the title string the
    harness typed -- that is the caller's claim, not the server's. This project
    already learned that lesson the expensive way (ow_reader's model-
    substitution guard, and 'out-of-band provenance is not provenance'). Returns
    None when no XML was written, which is itself the zero-line case."""
    p = RESULTS / f"{tk_broker.safe_stem(title)}.page.xml"
    if not p.exists():
        return None
    import re as _re
    m = _re.search(r"model_id=(\d+)",
                   p.read_text(encoding="utf-8", errors="replace")[:4000])
    return int(m.group(1)) if m else None


def score_one(lines, expect):
    """Score with the project's OWN comparator.

    PRIMARY is the first line, which is what ow_calibrate scored for the Qwen
    lane -- the two lanes must be measured the same way or the comparison is
    theatre. ANY-LINE is reported beside it as a strict UPPER BOUND: a card is
    one word, so a model that emits five lines and happens to hit the word on
    line 4 has not read the card, it has sprayed. Never quote any-line alone.
    """
    mode = "capital" if len(RE._norm(expect)) == 1 else "word"
    first = lines[0] if lines else ""
    agrees_first = RE._agrees(first, expect, mode) if first else False
    exact_first = bool(first) and RE._norm(first) == RE._norm(expect)
    agrees_any = any(RE._agrees(ln, expect, mode) for ln in lines)
    exact_any = any(RE._norm(ln) == RE._norm(expect) for ln in lines)

    # COMPARATOR-ARTIFACT GUARD. _agrees passes when expect.startswith(read[:4]),
    # so a ONE-CHARACTER read agrees with any expect starting with that letter:
    # _agrees('b', 'Bränner') is True. This lane's characteristic junk output is
    # exactly single characters ('t', '.', '1', 'e'), so that rule can manufacture
    # agreements out of noise. _agrees is NOT modified -- it is the instrument
    # that guards the seat and must be used as the engine uses it -- but every
    # agreement driven by a <3-character read is flagged so it can never be
    # quoted as a reading. (The 16 Sep lane had the same problem in reverse:
    # 'Mechanised' for Mechenried scored AGREE on the same prefix rule.)
    artifacts = [ln for ln in lines
                 if RE._agrees(ln, expect, mode) and len(RE._norm(ln)) < 3]
    return {"read_first": first, "read_all": lines, "n_lines": len(lines),
            "agrees": agrees_first, "exact": exact_first,
            "agrees_any_line": agrees_any, "exact_any_line": exact_any,
            "comparator_artifact": bool(artifacts), "artifact_lines": artifacts,
            "mode": mode}


def score(quiet_band):
    items = {i["id"]: i for i in load_manifest()}
    rows = [r for r in tk_broker.load_journal() if parse_title(r.get("title", ""))]
    recs = []
    for r in rows:
        meta = parse_title(r["title"])
        it = items.get(meta["item"])
        if not it:
            continue
        lines, status = read_lines(r["title"])
        # (a) which model does the SERVER say answered? (b) are the staged bytes
        # still the bytes that were paid for? Both are cheap, and an audition
        # that cannot answer them is reporting a label, not a measurement.
        answered = transcript_model_id(r["title"])
        staged_now = (sha1(ROOT / it["staged"])
                      if (ROOT / it["staged"]).exists() else None)
        rec = {"item": meta["item"], "kind": it["kind"], "model": meta["model"],
               "model_name": MODELS.get(meta["model"], str(meta["model"])),
               "run": meta["run"], "pool": it["pool"], "expect": it["expect"],
               "docId": r.get("docId"), "status": status,
               "staged_sha1": it["sha1"], "staged_sha1_now": staged_now,
               "pixels_intact": staged_now == it["sha1"],
               "answered_by_model_id": answered,
               "model_verified": (answered == meta["model"]) if answered else None,
               "upscale": it["upscale"], "collected": r.get("collected")}
        if it["expect"]:
            rec.update(score_one(lines, it["expect"]))
        else:
            rec.update({"read_first": lines[0] if lines else "",
                        "read_all": lines, "n_lines": len(lines),
                        "agrees": None, "exact": None})
        recs.append(rec)

    (OUT).mkdir(parents=True, exist_ok=True)
    (OUT / "scored.json").write_text(
        json.dumps({"scored_by": "reading_engine._agrees",
                    "primary_metric": "first line, as ow_calibrate scored the "
                                      "open-weights lane",
                    "determinism_cards_preregistered": DETERMINISM_PREREG,
                    "determinism_cards_added_after_run1": DETERMINISM_MEASURABLE,
                    "rows": recs}, indent=1, ensure_ascii=False),
        encoding="utf-8")

    def tally(rs):
        """Three OUTCOMES, never one rate.

        A card that produced ZERO TEXT LINES was not misread -- the layout stage
        never handed the HTR model a line to read. Folding those into a single
        'agree x/12' would report a pipeline failure as a reading failure and
        would make the lane look like a bad reader when it was never asked to
        read. They get their own column and stay in the denominator."""
        n = len(rs)
        if not n:
            return "n=0"
        nolines = sum(1 for r in rs if r["status"] != "ok")
        misread = sum(1 for r in rs if r["status"] == "ok" and not r["agrees"])
        ag = sum(1 for r in rs if r["agrees"])
        art = sum(1 for r in rs if r.get("comparator_artifact"))
        return (f"n={n}  engine-agree {ag}/{n}  exact "
                f"{sum(1 for r in rs if r['exact'])}/{n}  |  "
                f"misread {misread}  NO-LINES {nolines}"
                + (f"  [{art} comparator-artifact agreement(s)]" if art else ""))

    openrows = open_audition_rows()
    if openrows:
        print(f"*** {len(openrows)} audition job(s) ARE STILL OPEN -- this score "
              f"is INCOMPLETE. Run `wait` first. ***")
    stale = [r for r in recs if not r["pixels_intact"]]
    if stale:
        print(f"*** {len(stale)} row(s) whose staged image no longer matches the "
              f"sha1 that was submitted -- scores below are not attributable. ***")
    badmodel = [r for r in recs if r["model_verified"] is False]
    if badmodel:
        print(f"*** MODEL SUBSTITUTION: {len(badmodel)} transcript(s) were "
              f"produced by a different model_id than requested. ***")
        for r in badmodel:
            print(f"      {r['item']} requested {r['model']} answered "
                  f"{r['answered_by_model_id']}")

    print("=== TRANSKRIBUS SECOND-FAMILY AUDITION "
          "(scored by reading_engine._agrees) ===")
    for model in MODELS:
        mr = [r for r in recs if r["model"] == model and r["kind"] == "card"
              and r["run"] == 1]
        print(f"\n-- {MODELS[model]} (model {model}) --")
        for r in sorted(mr, key=lambda r: (r["pool"] != "ink-only", r["item"])):
            verdict = ("AGREE" if r["agrees"] else "DISAGREE")
            extra = " (exact)" if r["exact"] else ""
            if r["status"] != "ok":
                verdict, extra = r["status"].upper(), ""
            shown = r["read_first"] if r["n_lines"] <= 1 else \
                f"{r['read_first']} [+{r['n_lines']-1} more line(s)]"
            print(f"  {r['item']:<26} expect {str(r['expect']):<12} "
                  f"read {shown!r:34} -> {verdict}{extra}  "
                  f"[{r['pool'].split(' ')[0]}]")
        ink = [r for r in mr if r["pool"] == "ink-only"]
        tr = [r for r in mr if r["pool"] != "ink-only"]
        print(f"  INK-ONLY (22.15a standard)   : {tally(ink)}")
        circ = ("CIRCULAR - these expects ARE this model's own earlier output"
                if model == TITAN else
                "ADVERSE - these expects are the RIVAL model's output")
        print(f"  transcript-derived           : {tally(tr)}")
        print(f"      ^ {circ}")

    print("\n-- determinism re-run (pre-registered cards, run 1 vs run 2) --")
    for model in MODELS:
        for cid in DETERMINISM_CARDS:
            a = [r for r in recs if r["model"] == model and r["item"] == cid
                 and r["run"] == 1]
            b = [r for r in recs if r["model"] == model and r["item"] == cid
                 and r["run"] == 2]
            if not (a and b):
                print(f"  {MODELS[model]:<26} {cid}: incomplete "
                      f"(run1={len(a)} run2={len(b)})")
                continue
            same = a[0]["read_all"] == b[0]["read_all"]
            flip = a[0]["agrees"] != b[0]["agrees"]
            tag = "pre-registered" if cid in DETERMINISM_PREREG else "measurable"
            if not a[0]["n_lines"] and not b[0]["n_lines"]:
                # Two empty results are trivially equal. Printing IDENTICAL here
                # would report a hollow pass -- the card produced nothing to be
                # determinate about.
                print(f"  {MODELS[model]:<26} {cid} [{tag}]: VACUOUS - both runs "
                      f"produced ZERO text lines; determinism undefined")
                continue
            print(f"  {MODELS[model]:<26} {cid} [{tag}]: "
                  f"{'IDENTICAL' if same else 'DIFFERENT'} text "
                  f"({a[0]['n_lines']} vs {b[0]['n_lines']} line(s))"
                  f"{'  *** VERDICT FLIPPED ***' if flip else ''}")
            if not same:
                print(f"      run1 {a[0]['read_all']}")
                print(f"      run2 {b[0]['read_all']}")

    print("\n-- step-1 band (TARGET material: no expect exists, so _agrees "
          "cannot score it) --")
    for r in [r for r in recs if r["kind"].startswith("band")]:
        tag = "DIAGNOSTIC " if r["kind"] == "band-diagnostic" else ""
        body = ("withheld (contamination fence -- see scored.json)"
                if quiet_band and r["n_lines"] else repr(r["read_all"])[:400])
        print(f"  {tag}{r['model_name']:<26} {r['status']:<20} "
              f"{r['n_lines']} line(s)")
        print(f"      {body}")

    spent = len(rows)
    print(f"\ncredits: {spent} submit(s) journalled under the audition prefix "
          f"(Transkribus bills per page; every staged item is 1 page)")
    print(f"  broker rolling-24h counter: "
          f"{tk_broker.credits_last_24h(tk_broker.load_journal())}"
          f"/{tk_broker.CREDIT_CAP}")
    print(f"\nwritten: {OUT / 'scored.json'}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stage")
    sub.add_parser("plan")
    s = sub.add_parser("submit")
    s.add_argument("--scope", default="all",
                   choices=["all", "cards", "bands", "determinism"])
    s.add_argument("--model", type=int, required=True, choices=list(MODELS))
    s.add_argument("--run", type=int, default=1)
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--only", nargs="+", default=None,
                   help="restrict to these item ids (used for the 1-card probe)")
    sub.add_parser("reopen")
    w = sub.add_parser("wait")
    w.add_argument("--max-min", type=float, default=25)
    w.add_argument("--every", type=float, default=30)
    sc = sub.add_parser("score")
    sc.add_argument("--quiet-band", action="store_true",
                    help="print band line counts but not the band text")
    a = ap.parse_args()
    if a.cmd == "stage":
        return stage()
    if a.cmd == "plan":
        return plan()
    if a.cmd == "submit":
        return submit(a.scope, a.model, a.run, a.dry_run, a.only)
    if a.cmd == "reopen":
        return reopen()
    if a.cmd == "wait":
        return wait(a.max_min, a.every)
    if a.cmd == "score":
        return score(a.quiet_band)
    return 2


if __name__ == "__main__":
    sys.exit(main())
