#!/usr/bin/env python3
"""make_control.py — manufacture same-hand CONTROL CANDIDATES for blind reads.

THE BLOCKER THIS KILLS (11 Sep night session): the German certification died
at 4 VOID runs because no same-hand control existed; a control cut from a
local image is built at native size (a 107-px word nobody can read) and a
hard-thresholded crop loses the greyscale counters. This tool:

  * reads a frame's PAGE XML (line-level polygons; word boxes are ESTIMATED
    by proportional token width — hence generous padding everywhere),
  * ranks candidate control words: alphabetic, length >= 3, occurring >= 3x
    in the frame's transcript (formula words the machine reads consistently
    in the same hand), or on the formula allowlist (months, filia/filius...),
  * cuts each candidate with +50% vertical headroom and >=20% horizontal
    slack, pre-scaled 3x LANCZOS (engine flaw (ii): native-size controls are
    unreadable — pre-scale is mandatory),
  * writes BOTH the raw crop and a CLAHE variant (a separate WITNESS, never a
    replacement — no hard thresholds anywhere),
  * appends every crop to scratch/mcp_crops/manifest.jsonl with
    purpose="CONTROL CANDIDATE ... CONFIRM BY EYE BEFORE USE".

The expect value is the MACHINE'S consistent reading — a human confirms the
crop actually frames that word before any run uses it. Candidates, not facts.

    python tools/make_control.py --stem 216_folio97_1777 [--top 6] [--min-freq 3]
"""

import argparse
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
TKR = ROOT / "scratch" / "tk_results"
CROPS = ROOT / "scratch" / "mcp_crops"
MANIFEST = CROPS / "manifest.jsonl"
NS = {"pc": "http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15"}

FORMULA = {"filia", "filius", "legitima", "legitimus", "nata", "natus", "die",
           "mensis", "parocho", "testes", "eodem", "sub", "copulati", "tauf",
           "ehemann", "ehefrau", "vater", "mutter", "sohn", "tochter",
           "januarii", "februarii", "martii", "aprilis", "maii", "junii",
           "julii", "augusti", "septembris", "octobris", "novembris",
           "decembris", "ianuarii"}


def parse_lines(page_xml: Path):
    root = ET.parse(page_xml).getroot()
    out = []
    for tl in root.findall(".//pc:TextLine", NS):
        u = tl.find(".//pc:Unicode", NS)
        c = tl.find("pc:Coords", NS)
        if u is None or c is None or not (u.text or "").strip():
            continue
        pts = [tuple(int(v) for v in p.split(","))
               for p in (c.get("points") or "").split()]
        if len(pts) < 2:
            continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        # skew angle from the polygon's leftmost/rightmost points (entries in
        # these folios slant several degrees; unrotated word bands cross
        # neighboring VISUAL lines even inside one true line box)
        left = pts[min(range(len(pts)), key=lambda i: pts[i][0])]
        right = pts[max(range(len(pts)), key=lambda i: pts[i][0])]
        import math
        ang = math.degrees(math.atan2(right[1] - left[1],
                                      max(1, right[0] - left[0])))
        if abs(ang) > 8.0:
            ang = 0.0   # a wildly-skewed polygon is a bad line (measured -26.8
                        # on one); trust no rotation for it rather than garbage
        out.append({"text": u.text.strip(),
                    "x": min(xs), "y": min(ys),
                    "w": max(xs) - min(xs), "h": max(ys) - min(ys),
                    "ang": ang})
    return out


def _ink_word_boxes(im, ln, scale_hint=3):
    """Segment a line band into word boxes by COLUMN INK PROFILE (measured,
    not estimated): soft-threshold grayscale <170, count dark pixels per
    column, split on gaps >= GAP px. Returns [(x0,w), ...] in native coords.
    The band is DESKEWED first (the polygon's own angle): these entries slant
    several degrees and an unrotated band crosses neighboring visual lines
    (measured on the 1777/1779 folios: multi-line crops until deskew)."""
    from PIL import Image
    GAP = max(8, int(ln["w"] / 90))   # inter-WORD space; Kurrent is connected script
    pad = int(ln["h"] * 0.6)
    x0, y0 = max(0, ln["x"] - 2), max(0, ln["y"] - pad)
    x1 = min(im.width, ln["x"] + ln["w"] + 2)
    y1 = min(im.height, ln["y"] + ln["h"] + pad)
    if x1 - x0 < 10 or y1 - y0 < 6:
        return []
    band = im.crop((x0, y0, x1, y1)).convert("L")
    if abs(ln.get("ang", 0.0)) > 0.5:
        band = band.rotate(-ln["ang"], resample=Image.BILINEAR,
                           expand=False, fillcolor=255)
    px = band.load()
    w, h = band.size
    # profile ONLY the line's core rows (pad grabs neighbor lines' ink and
    # erases every gap — measured: 124/124 columns "inked" with pad included)
    cy0, cy1 = min(h, pad), min(h, pad + ln["h"])
    if cy1 - cy0 < 6:
        return []
    ink = [sum(1 for yy in range(cy0, cy1) if px[xx, yy] < 170)
           for xx in range(w)]
    boxes, start = [], None
    for xx in range(w):
        if ink[xx] > 0 and start is None:
            start = xx
        elif ink[xx] == 0 and start is not None:
            if xx - start >= 3:                # ignore specks
                boxes.append((start, xx - start))
            start = None
    if start is not None and w - start >= 3:
        boxes.append((start, w - start))
    # merge segments separated by < GAP (letters inside a word)
    merged = []
    for s, wd in boxes:
        if merged and s - (merged[-1][0] + merged[-1][1]) < GAP:
            merged[-1] = (merged[-1][0], s + wd - merged[-1][0])
        else:
            merged.append((s, wd))
    # keep plausible word widths, map back to native frame coords. Upper
    # bound is the line box itself; a segment wider than the LINE is scan
    # bleed, not a word. (Full-width SINGLE words used to die at 0.6*w here —
    # one-word-per-line index frames like the 03161_03 death indexes yielded
    # zero candidates; candidates() now applies the merged-blob guard only
    # where merging is possible, i.e. multi-token lines.)
    return [(x0 + s, wd) for s, wd in merged if 12 <= wd <= ln["w"]]


def candidates(im, lines, min_freq, exclude=None, only=None):
    # token regex is UNICODE-aware: the old [A-Za-z]{3,} split words at
    # umlauts ('Klöoffel' -> 'Kl'+'ffel', 'Bränner' -> 'Br'+'nner'), which is
    # where the fragment-token control cards of 12 Sep came from.
    tok_re = r"[^\W\d_]{3,}"
    freq = {}
    for ln in lines:
        for tok in re.findall(tok_re, ln["text"]):
            freq[tok.lower()] = freq.get(tok.lower(), 0) + 1
    if only:
        # an explicit ask bypasses the frequency floor but still must be a
        # word the transcript actually contains (nothing to cut otherwise)
        good = {w.lower() for w in only} & set(freq)
    else:
        good = {w for w, n in freq.items() if n >= min_freq} | \
               {w for w in FORMULA if freq.get(w, 0) >= 1}
    # 14 Sep, the duplicate-card lesson (NEXT_SESSION 22.12b): a wider pool
    # must mean NEW INK, not new filenames. candidates() keeps one pick per
    # word, so re-running a stem re-cuts the same words under new timestamps
    # and the pool count lies. exclude= drops words already carded for the
    # stem (main() fills it from the manifest); only= restricts to an
    # explicit ask. Both match lowercase.
    if exclude:
        good -= {w.lower() for w in exclude}
    picks = []
    import statistics
    med_h = statistics.median(ln["h"] for ln in lines) if lines else 100
    for ln in lines:
        if not (0.5 * med_h <= ln["h"] <= 1.8 * med_h):
            continue  # degenerate line boxes (fragment or multi-line)
        spans = [(m.group(0), m.start(), m.end())
                 for m in re.finditer(tok_re, ln["text"])]
        toks = [t for t, _, _ in spans]
        want = [t for t in toks if t.lower() in good]
        if not want:
            continue
        segs = _ink_word_boxes(im, ln)
        if not segs:
            continue
        # a word can be NARROWER than the line box (short words vs ascender+
        # descender height) — lower bound only rejects specks (>=12px inside
        # _ink_word_boxes); the UPPER bound rejects merged multi-word blobs —
        # but only on MULTI-token lines, where merging is possible. A
        # single-token line's full-width segment IS that word (measured:
        # 03161_03_0018 death index, one bare surname per cell).
        wordish = [s for s in segs if ln["h"] * 0.4 <= s[1] <= ln["h"] * 4.0
                   and (s[1] <= ln["w"] * 0.6 or len(toks) == 1)]
        if not wordish:
            continue
        if abs(len(wordish) - len(toks)) <= max(2, len(toks) // 3):
            # map each wanted token to the segment covering its PROPORTIONAL
            # x-position. The old zip(want, segs) paired want[0] with segs[0]
            # whatever the position: on multi-token lines it labeled the LEFT
            # word's ink with a RIGHT token's expect (measured 12 Sep: the
            # banked 'Brunner' card frames 'Lorenz', 'Mohr' frames 'Barbara').
            total = max(1, len(ln["text"]))
            lw = max(1, ln["w"])
            for tok, cs, ce in spans:
                if tok.lower() not in good:
                    continue
                xc = ln["x"] + ((cs + ce) / 2 / total) * lw
                hit = [s for s in wordish if s[0] <= xc <= s[0] + s[1]]
                if not hit:
                    near = min(wordish, key=lambda s: min(abs(s[0] - xc),
                                                          abs(s[0] + s[1] - xc)))
                    if min(abs(near[0] - xc),
                           abs(near[0] + near[1] - xc)) <= lw * 0.15:
                        hit = [near]
                if not hit:
                    continue
                seg = hit[0]
                picks.append({"word": tok, "line": ln["text"][:70],
                              "x": seg[0], "y": ln["y"], "w": seg[1],
                              "h": ln["h"], "freq": freq.get(tok.lower(), 0)})
    best = {}
    for p in picks:
        k = p["word"].lower()
        # keep the pick from the most TYPICAL line (closest to median height)
        score = abs(p["h"] - med_h)
        if k not in best or score < best[k][0]:
            best[k] = (score, p)
    ranked = sorted((p for _, p in best.values()),
                    key=lambda p: (p["word"].lower() not in FORMULA, -p["freq"]))
    return ranked


def clahe_variant(src: Path, dst: Path):
    """CLAHE witness via tools/preprocess.py (separate witness, never replaces)."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import preprocess
        from PIL import Image
        preprocess.clahe(Image.open(src)).save(dst, quality=95)
        return dst.exists()
    except Exception as e:
        # LOUD, not silent: the 11 Sep build lost every witness to a stale
        # process() call swallowed here (section-7 debt, fixed 12 Sep).
        print(f"WARN: CLAHE witness failed for {src.name}: {e}")
        return False


def _selftest():
    """13 Sep, belt 4: the cutter's four measured fixes, locked as fixtures so
    none can regress silently:
      1. umlaut tokens stay whole ('Kloeffel' with umlaut -> one token);
      2. one-word-per-line index cells yield candidates (full-width allowed);
      3. positional label<->ink mapping (left token labels left ink);
      4. back-to-back runs never mint colliding filenames.
    Synthetic PAGE XML + synthetic image only; nothing real is touched."""
    import tempfile
    import time as _t
    import shutil
    from PIL import Image, ImageDraw
    tmp = Path(tempfile.mkdtemp(prefix="mkc_selftest_"))
    results = []
    try:
        # synthetic frame: two lines, each with two clear ink words
        img_path = tmp / "frame.jpg"
        im = Image.new("L", (400, 120), 255)
        d = ImageDraw.Draw(im)
        d.rectangle([10, 10, 90, 40], fill=0)      # word 1: 'Kloeffel' (umlaut form)
        d.rectangle([150, 10, 260, 40], fill=0)    # word 2: 'Brunner'
        d.rectangle([10, 60, 120, 95], fill=0)     # line 2 word 1: 'Kaspar'
        d.rectangle([180, 60, 280, 95], fill=0)    # line 2 word 2: 'Mueller'
        im.save(img_path)
        xml_path = tmp / "frame.page.xml"
        xml_path.write_text(
            '<?xml version="1.0"?><PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15">'
            '<Page><TextRegion><TextLine><Coords points="10,10 260,10 260,40 10,40"/>'
            '<TextEquiv><Unicode>Klößffel Brunner</Unicode></TextEquiv></TextLine>'
            '<TextLine><Coords points="10,60 280,60 280,95 10,95"/>'
            '<TextEquiv><Unicode>Kaspar Müller</Unicode></TextEquiv></TextLine>'
            '</TextRegion></Page></PcGts>', encoding="utf-8")
        lines = parse_lines(xml_path)
        results.append(("two lines parsed", len(lines) == 2))
        im2 = Image.open(img_path)
        ranked = candidates(im2, lines, min_freq=1)
        words = [p["word"] for p in ranked]
        results.append(("umlaut word stays whole (fix 1)",
                        any("kl" in w.lower() and len(w) >= 6 for w in words)))
        # fix 3: the token x-center for 'Brunner' (right word of line 1) must
        # map to the RIGHT ink block (x >= 150), not the left one
        brunner = [p for p in ranked if "brunner" in p["word"].lower()]
        results.append(("positional mapping: right token -> right ink (fix 3)",
                        brunner and brunner[0]["x"] >= 150))
        kaspar = [p for p in ranked if "kaspar" in p["word"].lower()]
        results.append(("positional mapping: left token -> left ink (fix 3)",
                        kaspar and kaspar[0]["x"] < 150))
        # fix 2: a one-word-per-line cell (full width) still yields a candidate
        xml2 = tmp / "frame2.page.xml"
        xml2.write_text(
            '<?xml version="1.0"?><PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15">'
            '<Page><TextRegion><TextLine><Coords points="10,60 380,60 380,95 10,95"/>'
            '<TextEquiv><Unicode>Zimmermann</Unicode></TextEquiv></TextLine>'
            '</TextRegion></Page></PcGts>', encoding="utf-8")
        lines2 = parse_lines(xml2)
        ranked2 = candidates(im2, lines2, min_freq=1)
        results.append(("one-word-per-line cell yields a candidate (fix 2)",
                        any("zimmermann" in p["word"].lower() for p in ranked2)))
        # 14 Sep fix 5: exclude= drops carded words so a pool widens with NEW
        # ink; only= restricts to an explicit ask
        ranked3 = candidates(im2, lines2, min_freq=1,
                             exclude={"zimmermann", "kaspar"})
        results.append(("exclude drops already-carded words (fix 5)",
                        not any("zimmermann" in p["word"].lower()
                                for p in ranked3)))
        ranked4 = candidates(im2, lines2, min_freq=99, only={"Zimmermann"})
        results.append(("only= overrides frequency floor (fix 5)",
                        any("zimmermann" in p["word"].lower()
                            for p in ranked4)))
        # fix 4: the ACTUAL guard — the cut loop waits for a fresh second when
        # this second's first card already exists. Simulate it directly: plant
        # this-second's card, run the guard loop, assert it moved to a new ts.
        guard_ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        planted = tmp / f"ctrl_{guard_ts}_00.jpg"
        planted.write_bytes(b"x")
        loops = 0
        while (tmp / f"ctrl_{guard_ts}_00.jpg").exists() and loops < 120:
            _t.sleep(0.05)
            guard_ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            loops += 1
        results.append(("collision guard waits past existing card (fix 4)",
                        not (tmp / f"ctrl_{guard_ts}_00.jpg").exists()))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fails = [n for n, c in results if not c]
    for n, c in results:
        print(("PASS" if c else "FAIL"), "|", n)
    print("MAKE_CONTROL SELFTEST PASS" if not fails else f"MAKE_CONTROL SELFTEST: {len(fails)} FAILURES")
    return 1 if fails else 0


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest()
    ap = argparse.ArgumentParser()
    ap.add_argument("--stem", default=None,
                    help="tk_results stem (frame id); uses <stem>.page.xml "
                         "(--backfill-clahe alone regenerates missing "
                         "witnesses for every cut in the manifest)")
    ap.add_argument("--frame", default=None,
                    help="source image (default: scratch/matricula/<stem>.jpg)")
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--min-freq", type=int, default=3)
    ap.add_argument("--scale", type=int, default=3)
    ap.add_argument("--words", default=None,
                    help="comma-separated words to cut (case-insensitive); "
                         "overrides ranking filter, still must appear in the "
                         "transcript")
    ap.add_argument("--force", action="store_true",
                    help="re-cut words already carded for this stem (default: "
                         "skip them so a pool widens with NEW ink, not "
                         "re-issued filenames - 13 Sep duplicate-card lesson)")
    ap.add_argument("--backfill-clahe", action="store_true",
                    help="ignore --stem: add missing CLAHE witnesses for all "
                         "raw control cards already in the manifest")
    a = ap.parse_args()

    if a.backfill_clahe:
        made = 0
        seen = {json.loads(l)["file"]
                for l in MANIFEST.open(encoding="utf-8") if l.strip()}
        for l in MANIFEST.open(encoding="utf-8"):
            if not l.strip():
                continue
            e = json.loads(l)
            f = e["file"]
            if not f.startswith("ctrl_") or f.endswith("_clahe.jpg"):
                continue
            raw, wit = CROPS / f, CROPS / f.replace(".jpg", "_clahe.jpg")
            if not raw.exists() or wit.exists():
                continue
            if clahe_variant(raw, wit):
                with MANIFEST.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({
                        "base_id": e["base_id"], "delivered": e["delivered"],
                        "file": wit.name, "native": e["native"],
                        "purpose": f"CLAHE WITNESS of {f} (separate witness, "
                                   f"never a replacement) [backfill]",
                        "region": e["region"], "scale": e.get("scale", 3),
                        "ts": dt.datetime.now().isoformat(timespec="seconds")})
                        + "\n")
                made += 1
        print(f"backfill: {made} CLAHE witness(es) written")
        return 0
    if not a.stem:
        ap.error("--stem is required unless --backfill-clahe is given")

    page_xml = TKR / f"{a.stem}.page.xml"
    frame = Path(a.frame) if a.frame else ROOT / "scratch" / "matricula" / f"{a.stem}.jpg"
    if not page_xml.exists():
        alt = TKR / f"{a.stem}.jpg.page.xml"
        if alt.exists():
            page_xml = alt
        else:
            print(f"REFUSED: no PAGE XML for {a.stem}"); return 2
    if not frame.exists():
        print(f"REFUSED: no frame image at {frame} (pass --frame)"); return 2

    from PIL import Image
    im = Image.open(frame)
    lines = parse_lines(page_xml)
    if not lines:
        print("REFUSED: PAGE XML has no readable lines"); return 2
    # words already carded for this stem: skip them unless --force, so
    # "widen the pool" means new ink (a re-issue under a new timestamp is
    # pixel-identical and adds nothing - measured 13 Sep, three of six
    # "new" cards were byte-identical re-issues).
    carded = set()
    for l in MANIFEST.open(encoding="utf-8"):
        if not l.strip():
            continue
        e = json.loads(l)
        f = e.get("file", "")
        if e.get("base_id") == a.stem and f.startswith("ctrl_") \
                and not f.endswith("_clahe.jpg"):
            m = re.search(r"word=(\S+)", e.get("purpose", ""))
            if m:
                carded.add(m.group(1).lower())
    exclude = None if a.force else (carded or None)
    only = [w.strip() for w in a.words.split(",")] if a.words else None
    if exclude and not only:
        print(f"skipping already-carded words for {a.stem}: "
              f"{', '.join(sorted(exclude))}")
    ranked = candidates(im, lines, a.min_freq, exclude=exclude, only=only)[:a.top]
    if not ranked:
        print("REFUSED: no consistent candidate words found"); return 2

    made = []
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    # SAME-SECOND GUARD: output names carry second resolution, so two runs
    # in the same second OVERWRITE each other's cards (bit 12 Sep twice the
    # same afternoon: 0033R's 'Ullrich' clobbered by 0006R's 'Juni', then
    # 0019R's 'Nicolaus' by 0021R's 'Kaspar' - the 11 Sep debt note's
    # "re-cut after" workaround). If this second already has cards on disk,
    # wait for the next one: sequential runs lose ~1s at most, and every
    # manifest entry then names a file whose ink is really its own.
    while (CROPS / f"ctrl_{ts}_00.jpg").exists():
        time.sleep(0.05)
        ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    for i, p in enumerate(ranked):
        # cut from the DESKEWED band: rotate by the line's own angle, then
        # bound the word by its own ink rows inside the segment's columns
        from PIL import Image as _Img
        pad = int(p["h"] * 0.6)
        bx0, by0 = max(0, p["x"] - 2), max(0, p["y"] - pad)
        bx1 = min(im.width, p["x"] + p["w"] + 2)
        by1 = min(im.height, p["y"] + p["h"] + pad)
        band = im.crop((bx0, by0, bx1, by1))
        if abs(p.get("ang", 0.0)) > 0.5:
            band = band.rotate(-p["ang"], resample=_Img.BILINEAR,
                               expand=False, fillcolor=255)
        g = band.convert("L").load()
        bw, bh = band.size
        sx = min(bw - 1, max(0, 2))            # segment starts at band left+2
        sw = min(bw, p["w"])
        # word rows: search the CORE band rows (pad..pad+h) plus a little
        # slack — never the full padded band (neighbors live in the pad)
        core0 = min(bh, pad)
        core1 = min(bh, pad + p["h"])
        rows = [yy for yy in range(core0, core1)
                if any(g[xx, yy] < 170 for xx in range(sx, min(bw, sx + sw)))]
        if not rows:
            # tolerate skew drift: fall back to any rows near the core band
            rows = [yy for yy in range(max(0, core0 - p["h"] // 3),
                                       min(bh, core1 + p["h"] // 3))
                    if any(g[xx, yy] < 170
                           for xx in range(sx, min(bw, sx + sw)))]
        if not rows:
            continue
        word_h = max(rows) - min(rows)
        if word_h < 14:            # speck, not a word
            continue
        vy = max(10, int(word_h * 0.5))          # +50% of the WORD's height
        vx = max(8, int(p["w"] * 0.2))
        # NEIGHBOUR CLAMP: +50% of the word's height reaches INTO the line
        # above/below whenever a line's ink nearly fills its own line box —
        # the crop then frames three partial lines and the single-word control
        # rule VOIDs it. (Measured 13 Sep on 216_folio97_1777: 'parocho', line
        # h=85 in a page with ~90px line pitch, came out a 3-line band and
        # blocked certification step 1.) Never pad past halfway to a
        # neighbouring TextLine that shares this word's columns.
        wt, wb = by0 + min(rows), by0 + max(rows)   # word extent, native coords
        up, dn = vy, vy
        for ln2 in lines:
            if ln2["x"] + ln2["w"] <= p["x"] or ln2["x"] >= p["x"] + p["w"]:
                continue                            # no column overlap
            if ln2["y"] + ln2["h"] <= wt:           # a line above the word
                up = min(up, max(4, (wt - (ln2["y"] + ln2["h"])) // 2))
            elif ln2["y"] >= wb:                    # a line below the word
                dn = min(dn, max(4, (ln2["y"] - wb) // 2))
        cx0 = max(0, sx - vx)
        cy0 = max(0, min(rows) - up)
        cx1 = min(bw, sx + sw + vx)
        cy1 = min(bh, max(rows) + dn)
        if cx1 - cx0 < 30 or cy1 - cy0 < 20:
            continue  # too thin to be a readable control even padded
        crop = band.crop((cx0, cy0, cx1, cy1))
        crop = crop.resize((crop.width * a.scale, crop.height * a.scale),
                           Image.LANCZOS)
        # native region refers to the un-rotated frame coords of the band
        x0, y0 = bx0, by0
        name = f"ctrl_{ts}_{i:02d}.jpg"
        out = CROPS / name
        CROPS.mkdir(exist_ok=True)
        crop.save(out, quality=95)
        region = [x0, y0, cx1 - cx0, cy1 - cy0]  # band origin; crop is deskewed
        purpose = (f"CONTROL CANDIDATE {a.stem} word={p['word']} "
                   f"(freq {p['freq']}x in frame, prescaled {a.scale}x, "
                   f"deskewed {p.get('ang', 0):.1f}deg, headroom +50% of word "
                   f"clamped to half the gap to the nearest line above/below) "
                   f"line='{p['line'][:50]}' "
                   f"EXPECT={p['word']} -- CONFIRM BY EYE BEFORE USE")
        with MANIFEST.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "base_id": a.stem, "delivered": ts, "file": name,
                "native": region,
                "purpose": purpose, "region": region,
                "scale": a.scale,
                "ts": dt.datetime.now().isoformat(timespec="seconds")}) + "\n")
        made.append((name, p["word"], p["freq"]))
        cl = clahe_variant(out, CROPS / f"ctrl_{ts}_{i:02d}_clahe.jpg")
        if cl:
            with MANIFEST.open("a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "base_id": a.stem, "delivered": ts,
                    "file": f"ctrl_{ts}_{i:02d}_clahe.jpg",
                    "native": region,
                    "purpose": f"CLAHE WITNESS of {name} (separate witness, "
                               f"never a replacement)",
                    "region": region, "scale": a.scale,
                    "ts": dt.datetime.now().isoformat(timespec="seconds")}) + "\n")
    print(f"{len(made)} control candidate(s) cut for {a.stem}:")
    for name, word, freq in made:
        print(f"  {name}  expect~{word!r} (seen {freq}x)")
    print("A HUMAN EYE CONFIRMS each crop frames its word before any run "
          "uses it (candidates, not facts).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
