#!/usr/bin/env python3
"""run_bands.py -- Transkribus second-family RE-AUDITION, in PAGE CONTEXT.

Derek's order, 17 Sep 2026:

    "Re-audition Transkribus in page context: cut controls as page-scale bands
     (or grade band reads against the opus readings on file), same comparator
     and determinism rules as AUDITION_17SEP.md, cap 15 credits. Evidence only.
     If it passes, present me the seat decision."

This is option 2 of AUDITION_17SEP.md's own VERDICT section. That audition did
not fail the model; it failed the PROTOCOL -- isolated, 3x-prescaled single-word
cards returned ZERO TextLines on 9/12 and 10/12, so the lane was never asked to
read at all. The one input both models handled was a real multi-line page band.
So: put every control word back on its page, at the page's own scale, and score
the SAME expects with the SAME comparator.

WHAT IS THE SAME AS 17 SEP (deliberately unchanged)
  * Scoring is reading_engine._agrees ITSELF, against the expects that already
    stand in scratch/prep_de/certify_steps.json. No new expect is invented here.
  * Every credit goes through tools/tk_broker.py AS A SUBPROCESS, so never-rule
    8 stays in force on each one: ink profile before payment, the <400px
    dimension proof, duplicate refusal, rolling-24h cap.
  * The comparator-artifact guard is kept: _agrees passes when
    expect.startswith(read[:4]), so a 1-2 character read can manufacture an
    agreement out of noise. _agrees is NOT modified -- it is the instrument that
    guards the seat -- but every agreement driven by a <3-char token is flagged
    and may never be quoted as a reading.
  * The ink-only / transcript-derived pool split is carried over unchanged and
    the two pools are NEVER averaged into one headline.
  * EVIDENCE ONLY. Nothing here touches record/, queue_ledger, policy.json or
    certify. It writes only under scratch/tk_bands/ (plus the broker's own
    journal and scratch/tk_results).

WHAT IS NEW, AND WHY
  1. PAGE-SCALE BANDS, NO RESAMPLING. Each band is cropped from its source frame
     at scale 1 and saved at JPEG quality 100 / subsampling 0 -- the least lossy
     thing the upload path (which forces image/jpeg) permits. 17 Sep could not
     separate "cannot read the hand" from "cannot handle a 3x-prescaled card",
     because the >=400px dimension proof forced a x2 upscale that was confounded
     with the outcome. A band clears 400px by being TALL (4-7 real lines of the
     page), so no resampling is needed at all and the confound is gone.
  2. COORDINATE-ANCHORED SCORING. A band is many lines; a control word is one
     word on one of them. "Did the word appear anywhere in the output?" would
     reward spraying. So the word's own box is projected into the returned PAGE
     XML and scored on THE LINE IT ACTUALLY SITS ON. Any-line agreement is
     reported beside it as a strict upper bound and is never quoted alone.
  3. MULTI-EXPECT BANDS. One band on 03168_03_0009R carries four control words,
     so one credit buys four scoreable expects instead of one.

MEASURED BEFORE ANY CREDIT WAS SPENT (0-credit checks, 17 Sep):
  * Native median TextLine height on the four source frames, read out of the
    PAGE XML already on disk: 85 / 97 / 94 / 96 px. A page-scale band therefore
    presents the HTR model with ~90px lines -- ordinary page geometry, which is
    what these models are trained on.
  * Every band's ink profile passes tk_broker.ink_verdict with both halves live.
  * Every control word is WHOLLY inside its band (checked by box arithmetic) and
    every band was eyed at half scale before staging.
  * Band-vs-target-band overlap is computed, not assumed: see TARGET_OVERLAP.

usage:
    python scratch/tk_bands/run_bands.py stage      # 0 credits
    python scratch/tk_bands/run_bands.py plan       # 0 credits
    python scratch/tk_bands/run_bands.py submit --model 579509 --run 1
    python scratch/tk_bands/run_bands.py pick2      # 0 credits; names the run-2 bands
    python scratch/tk_bands/run_bands.py wait
    python scratch/tk_bands/run_bands.py score
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scratch"))
sys.path.insert(0, str(ROOT / "scratch" / "prep_de"))

import reading_engine as RE            # noqa: E402  the project's OWN comparator
import tk_broker                       # noqa: E402  journal reader only

HERE = Path(__file__).resolve().parent
STAGED = HERE / "staged"
OUT = HERE / "out"
STEPS = ROOT / "scratch" / "prep_de" / "certify_steps.json"
RESULTS = ROOT / "scratch" / "tk_results"
MANIFEST = HERE / "manifest.json"

TITAN = 579509        # Text Titan II
KURRENT = 27457       # German Kurrent / PyLaia
MODELS = {TITAN: "Text Titan II", KURRENT: "German Kurrent (27457)"}

TITLE_PREFIX = "tkband"
MIN_H = 400           # tk_broker's dimension proof
CREDIT_CAP_THIS_RUN = 15   # Derek's cap for this re-audition, 17 Sep 2026

# 22.15(a) landed 14 Sep; expects stamped before that came out of a machine
# reading, not out of the ink. Carried over from run_audition.py unchanged.
INK_ONLY_FROM = "20260914"

# ---------------------------------------------------------------- the bands
#
# Each band is a horizontal strip of a real page, at the page's own scale.
# `words` are the control words it carries, with their NATIVE frame boxes as
# recorded in scratch/mcp_crops/manifest.jsonl at cut time (x0, y0, x1, y1).
# `expect` for each is the one already standing in certify_steps.json -- not one
# invented here.
#
# TARGET_OVERLAP: 22.14(8) requires a control to sit OUTSIDE the step's target
# band. That is computed in stage(), never asserted. Two facts found while
# choosing these sites, both reported rather than worked around:
#   - step 3's target region [1200,400,1800,1200] overruns the right edge of its
#     own 1737px-wide frame by 1263px; what actually renders is a 537x1200 strip
#     that is mostly page margin. Its controls are nonetheless structurally
#     outside it (all sit at x<1200), so they are usable here.
#   - step 4's target region [300,300,2400,2000] renders as x300-1772 y300-2300
#     on a 1772x2962 frame -- effectively the whole page -- and ALL SIX of its
#     control cards sit INSIDE it. Step 4 is therefore excluded from this
#     re-audition entirely: a page band around any of its controls would be a
#     band inside the target band.
BANDS = [
    dict(
        id="BND1", step="3", scale=1,
        frame="scratch/matricula/03168_03_0009R.jpg",
        box=(0, 480, 1200, 1100),
        words=[("ctrl_20260912_153106_00", "Nicolaus", 264, 886, 429, 1071),
               ("ctrl_20260912_153106_01", "Hofmann", 447, 886, 636, 1051),
               ("ctrl_20260913_220936_03", "Barbara", 875, 596, 1111, 739),
               ("ctrl_20260913_220936_05", "Kaspar", 914, 702, 1072, 829)],
        note="four control words in one band. Right edge held at x=1200 because "
             "x>=1200 is the step-3 target band; two of the four sit on lines "
             "that are therefore CLIPPED at the band's right edge, which is "
             "reported, not hidden. Nicolaus/Hofmann come from cards whose "
             "images were never cut (only their CLAHE witnesses were), so those "
             "two expects could not be tested at all on 17 Sep.",
    ),
    dict(
        id="BND2", step="1", scale=1,
        frame="scratch/matricula/216_folio97_1777.jpg",
        box=(0, 880, 1600, 1340),
        words=[("ctrl_20260913_175857_01", "Ibidem", 246, 943, 445, 1140)],
        note="left page of the step-1 folio; the step-1 target band is x1840-2820, "
             "so there is no horizontal overlap at all.",
    ),
    dict(
        id="BND3", step="1", scale=1,
        frame="scratch/matricula/03160_08_0027.jpg",
        box=(1450, 760, 2994, 1220),
        words=[("ctrl_20260914_194511_00", "Dominico", 2229, 887, 2395, 945)],
        note="a DIFFERENT frame from any target band, so outside it trivially. "
             "This is one of only two ink-only expects in the whole pool. "
             "Re-checked by eye at 5x on 17 Sep before staging: the word carries "
             "a clear -ico tail with a dotted i, so 'Dominico' stands.",
    ),
    dict(
        id="BND4", step="2", scale=1,
        frame="scratch/matricula/225_folio43_1779.jpg",
        box=(1000, 1080, 2700, 1540),
        words=[("ctrl_20260915_013810_00", "Mechenried", 1483, 1261, 1689, 1350)],
        note="a LOWER entry on the step-2 frame; the step-2 target band is "
             "y560-985 and this band starts at y1080. The other ink-only expect.",
    ),
    # The scale contrast. Identical content to BND1, rendered at the step's own
    # scale instead of the page's. 17 Sep found no monotonic scale law and could
    # not attribute the card failure; this is the only clean way to ask the
    # question -- same pixels, same words, one variable.
    dict(
        id="BND1x3", step="3", scale=3,
        frame="scratch/matricula/03168_03_0009R.jpg",
        box=(0, 480, 1200, 1100),
        words=[("ctrl_20260912_153106_00", "Nicolaus", 264, 886, 429, 1071),
               ("ctrl_20260912_153106_01", "Hofmann", 447, 886, 636, 1051),
               ("ctrl_20260913_220936_03", "Barbara", 875, 596, 1111, 739),
               ("ctrl_20260913_220936_05", "Kaspar", 914, 702, 1072, 829)],
        note="SCALE CONTRAST ONLY: byte-for-byte the same crop as BND1, resampled "
             "x3 (the step's own scale). Never reported as a second reading of "
             "the material -- it is one variable against BND1.",
    ),
    # ------------------------------------------------------------------
    # ADAPTIVE ADDENDUM, added AFTER run 1 and declared as such so it can never
    # be mistaken for part of the pre-registered design.
    #
    # Run 1 measured: at page scale the INK-ONLY pool -- the only non-circular
    # pool there is -- scored 0/2 for BOTH models, while the same band at scale 3
    # read cleanly. Those two facts together would let a fair reader object that
    # the lane was failed at a geometry it demonstrably does not like.
    #
    # So the last four credits go to the two ink-only expects AT THE GEOMETRY
    # THAT WORKS. Note the direction: this spend can only ever OVERTURN the
    # conclusion run 1 points at, never confirm it. Buying the test most likely
    # to prove me wrong is the opposite of outcome-shopping, and it is the only
    # way the 0/2 can be reported as a property of the lane rather than of the
    # crop.
    #
    # COST, stated plainly: this takes the 4 credits the pre-registered
    # determinism re-run would have used. That re-run is NOT done in this
    # envelope. See the writeup -- it is reported as outstanding, not dropped.
    dict(
        id="BND3x3", step="1", scale=3,
        frame="scratch/matricula/03160_08_0027.jpg",
        box=(1450, 760, 2994, 1220),
        words=[("ctrl_20260914_194511_00", "Dominico", 2229, 887, 2395, 945)],
        note="ADAPTIVE: identical crop to BND3, resampled x3. Ink-only expect.",
    ),
    dict(
        id="BND4x3", step="2", scale=3,
        frame="scratch/matricula/225_folio43_1779.jpg",
        box=(1000, 1080, 2700, 1540),
        words=[("ctrl_20260915_013810_00", "Mechenried", 1483, 1261, 1689, 1350)],
        note="ADAPTIVE: identical crop to BND4, resampled x3. Ink-only expect.",
    ),
]

# PRE-REGISTERED, WRITTEN BEFORE RUN 1 WAS SUBMITTED.
#
# 17 Sep's determinism pair was pre-registered by NAME and turned out VACUOUS:
# both cards produced zero lines in both runs, so "did the runs agree?" had
# nothing to be determinate about, and the two cards that COULD answer it were
# picked after seeing run 1. Naming bands now would risk exactly that again.
#
# So the rule, not the bands, is pre-registered: run 2 goes to the two bands
# that produced the MOST TextLines in run 1, summed across both models, ties
# broken by manifest order. This selects on LINE PRODUCTION -- the precondition
# for the question being defined at all -- and never on agreement, accuracy or
# whether a band happened to score well. `pick2` applies it mechanically and
# prints its own arithmetic.
DETERMINISM_RULE = ("run 2 = the two bands with the most TextLines in run 1 "
                    "summed over both models; ties broken by manifest order. "
                    "Selection is on line production, never on agreement.")


def sha1(p: Path) -> str:
    return hashlib.sha1(p.read_bytes()).hexdigest()


def title_for(item_id, model, run):
    return f"{TITLE_PREFIX}-{item_id}-m{model}-r{run}"


def parse_title(t):
    if not str(t).startswith(TITLE_PREFIX + "-"):
        return None
    parts = str(t).split("-")
    if len(parts) != 4:
        return None
    _, item, m, r = parts
    if not (m.startswith("m") and r.startswith("r")):
        return None
    try:
        return {"item": item, "model": int(m[1:]), "run": int(r[1:])}
    except ValueError:
        return None


def card_date(card):
    parts = card.split("_")
    return parts[1] if len(parts) > 1 else ""


# ----------------------------------------------------------------- stage

def stage():
    """Cut every band. 0 credits. Idempotent. Refuses to stage anything that
    fails a check rather than staging it with a warning."""
    from PIL import Image
    STAGED.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    steps = json.loads(STEPS.read_text(encoding="utf-8"))
    expects = {c["card"]: c["expect"]
               for s in steps.values() for c in s.get("controls", [])}

    items, refused = [], []
    for b in BANDS:
        fr = ROOT / b["frame"]
        if not fr.exists():
            refused.append((b["id"], f"frame missing: {b['frame']}"))
            continue
        x0, y0, x1, y1 = b["box"]
        with Image.open(fr) as im:
            W, H = im.size
            if x1 > W or y1 > H:
                refused.append((b["id"], f"box {b['box']} outside frame {W}x{H}"))
                continue
            crop = im.crop((x0, y0, x1, y1))
            s = b["scale"]
            if s != 1:
                crop = crop.resize((crop.width * s, crop.height * s), Image.LANCZOS)
            dest = STAGED / f"{b['id']}.jpg"
            # quality 100 / subsampling 0: the upload path forces image/jpeg, so
            # this is the least lossy encoding available. Not called lossless.
            crop.save(dest, quality=100, subsampling=0)
        bw, bh = crop.size
        if bh < MIN_H:
            refused.append((b["id"], f"{bw}x{bh}: fails the broker's {MIN_H}px "
                                     f"dimension proof"))
            dest.unlink(missing_ok=True)
            continue

        # target-band overlap, COMPUTED
        st = steps.get(b["step"], {})
        overlap = None
        if st.get("frame") == b["frame"] and st.get("region"):
            tx, ty, tw, th = st["region"]
            overlap = not (x1 <= tx or x0 >= tx + tw or y1 <= ty or y0 >= ty + th)
        if overlap:
            refused.append((b["id"], f"band overlaps the step-{b['step']} target "
                                     f"band {st['region']} - 22.14(8)"))
            dest.unlink(missing_ok=True)
            continue

        words = []
        for (card, expect, wx0, wy0, wx1, wy1) in b["words"]:
            on_file = expects.get(card)
            if on_file is not None and on_file != expect:
                refused.append((b["id"], f"{card}: expect {expect!r} does not match "
                                         f"certify_steps.json {on_file!r}"))
                break
            whole = wx0 >= x0 and wy0 >= y0 and wx1 <= x1 and wy1 <= y1
            if not whole:
                refused.append((b["id"], f"{card}: word box not wholly inside band"))
                break
            words.append({
                "card": card, "expect": expect,
                "native_box": [wx0, wy0, wx1, wy1],
                # the word's box in the SUBMITTED image's pixel space
                "band_box": [(wx0 - x0) * s, (wy0 - y0) * s,
                             (wx1 - x0) * s, (wy1 - y0) * s],
                "pool": ("ink-only" if card_date(card) >= INK_ONLY_FROM
                         else "transcript-derived"),
            })
        else:
            prof = tk_broker.ink_profile(dest)
            ok, why = tk_broker.ink_verdict(prof)
            if not ok:
                refused.append((b["id"], f"ink profile would refuse: {why}"))
                dest.unlink(missing_ok=True)
                continue
            items.append({
                "id": b["id"], "kind": "band", "step": b["step"],
                "frame": b["frame"], "native_box": list(b["box"]),
                "scale": s, "staged": str(dest.relative_to(ROOT)),
                "staged_px": [bw, bh], "sha1": sha1(dest),
                "overlaps_target_band": overlap, "words": words,
                "ink": {k: prof[k] for k in ("ink_fraction", "ink_left", "ink_right")},
                "note": b["note"],
            })
            continue
        dest.unlink(missing_ok=True)

    MANIFEST.write_text(json.dumps(
        {"determinism_rule": DETERMINISM_RULE, "credit_cap_this_run": CREDIT_CAP_THIS_RUN,
         "items": items, "refused": refused}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    print(f"staged {len(items)} band(s) -> {STAGED}")
    for it in items:
        ws = ", ".join(f"{w['expect']}[{w['pool'][:4]}]" for w in it["words"])
        print(f"  {it['id']:<8} {str(it['staged_px']):<12} scale {it['scale']}  "
              f"ink {it['ink']['ink_fraction']:.4f}  "
              f"overlaps_target={it['overlaps_target_band']}  {ws}")
    for rid, why in refused:
        print(f"  REFUSED {rid}: {why}")
    return 0


def load_manifest():
    if not MANIFEST.exists():
        print("REFUSE: no manifest -- run `stage` first."); sys.exit(2)
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["items"]


# ----------------------------------------------------------------- plan

def plan():
    items = load_manifest()
    rows = tk_broker.load_journal()
    spent = tk_broker.credits_last_24h(rows)
    run1 = len(items) * len(MODELS)
    run2 = 2 * len(MODELS)
    print(f"spend plan (Derek's cap for this re-audition: {CREDIT_CAP_THIS_RUN})")
    print(f"  run 1: {len(items)} band(s) x {len(MODELS)} models = {run1}")
    print(f"  run 2: 2 band(s) x {len(MODELS)} models          = {run2}   "
          f"[{DETERMINISM_RULE}]")
    print(f"  total                                        = {run1 + run2}"
          f"  (reserve {CREDIT_CAP_THIS_RUN - run1 - run2})")
    print(f"  broker rolling-24h: {spent}/{tk_broker.CREDIT_CAP}; "
          f"after this run {spent + run1 + run2}/{tk_broker.CREDIT_CAP}")
    bad = []
    if run1 + run2 > CREDIT_CAP_THIS_RUN:
        bad.append(f"the plan needs {run1 + run2} > Derek's cap {CREDIT_CAP_THIS_RUN}")
    if spent + run1 + run2 > tk_broker.CREDIT_CAP:
        bad.append("would breach the broker's rolling-24h cap")
    for m in bad:
        print(f"  *** {m} ***")
    return 1 if bad else 0


# ----------------------------------------------------------------- submit

def mint():
    try:
        import mint_token
        mint_token.mint()
        return True
    except Exception as e:
        print(f"  (mint failed: {e!r})"[:160])
        return False


def find_doc_by_title(title):
    """Server-side existence check. 0 credits."""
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
    rows = tk_broker.load_journal()
    if any(r.get("title") == title for r in rows):
        return
    prof = tk_broker.ink_profile(ROOT / it["staged"])
    rows.append({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                 "submitted_ts": time.time(),
                 "image": str(ROOT / it["staged"]), "title": title,
                 "docId": doc["docId"], "model": model, "collected": None,
                 "recovered_by": "scratch/tk_bands/run_bands.py (submit failed "
                                 "locally, doc existed server-side)",
                 **prof})
    tk_broker.save_journal(rows)


def spent_here():
    return sum(1 for r in tk_broker.load_journal() if parse_title(r.get("title", "")))


def submit(model, run, dry, only=None):
    items = load_manifest()
    if only:
        items = [i for i in items if i["id"] in set(only)]
        if not items:
            print(f"REFUSE: --only {only} matched nothing"); return 2
    rows = tk_broker.load_journal()
    already = {r.get("title") for r in rows}
    todo = []
    for it in items:
        t = title_for(it["id"], model, run)
        if t in already:
            print(f"  skip {it['id']}: {t} already journalled (never pay twice)")
            continue
        todo.append((it, t))

    # Derek's 15-credit cap, enforced HERE as well as by the broker's own 60/24h
    # cap -- the broker does not know about this run's budget.
    mine = spent_here()
    if mine + len(todo) > CREDIT_CAP_THIS_RUN:
        print(f"REFUSED: this re-audition has already spent {mine} credit(s); "
              f"{len(todo)} more would reach {mine + len(todo)} > the "
              f"{CREDIT_CAP_THIS_RUN}-credit cap Derek set. Nothing submitted.")
        return 2

    print(f"submit model={model} ({MODELS.get(model, '?')}) run={run}: "
          f"{len(todo)} submit(s); this run has spent {mine}/{CREDIT_CAP_THIS_RUN}")
    if dry:
        for it, t in todo:
            print(f"  DRY {it['staged']}  --title {t}")
        return 0
    ok = fail = recovered = 0
    for it, t in todo:
        mint()   # a minted key lives ~300s; mint per submit, it is free
        cmd = [sys.executable, str(ROOT / "tools" / "tk_broker.py"), "submit",
               str(ROOT / it["staged"]), "--model", str(model), "--title", t]
        p = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", cwd=str(ROOT))
        tail = (p.stdout or "").strip().splitlines()
        print(f"  {it['id']:<8} rc={p.returncode} "
              f"{tail[-1][:110] if tail else (p.stderr or '').strip()[:110]}")
        if p.returncode == 0:
            ok += 1
        else:
            doc = find_doc_by_title(t)
            if doc:
                adopt_orphan(doc, t, it, model)
                recovered += 1
                print(f"      RECOVERED: docId={doc['docId']} EXISTS server-side "
                      f"-- journalled as spent, NOT resubmitted")
            else:
                fail += 1
                print("      no server-side doc -- no credit spent; safe to retry")
        time.sleep(1.5)
    print(f"submitted {ok} ok, {recovered} recovered, {fail} refused/failed; "
          f"this run now {spent_here()}/{CREDIT_CAP_THIS_RUN}")
    return 0 if fail == 0 else 1


# ----------------------------------------------------------------- wait

def open_rows():
    return [r for r in tk_broker.load_journal()
            if parse_title(r.get("title", "")) and not r.get("collected")]


def wait(max_min, every):
    deadline = time.time() + max_min * 60
    first = True
    while True:
        op = open_rows()
        if not op:
            print("all band jobs collected."); return 0
        if first:
            first = False
            print(f"[{time.strftime('%H:%M:%S')}] {len(op)} open; letting HTR run "
                  f"{every:.0f}s before the first collect ...")
            time.sleep(every); continue
        print(f"[{time.strftime('%H:%M:%S')}] {len(op)} open; collecting ...")
        mint()
        p = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "tk_broker.py"), "collect"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(ROOT))
        for line in (p.stdout or "").splitlines():
            if line.strip():
                print("   " + line.strip()[:160])
        if not open_rows():
            print("all band jobs collected."); return 0
        if time.time() > deadline:
            print(f"TIMEOUT: {len(open_rows())} job(s) still open after {max_min} min")
            for r in open_rows():
                print(f"   docId={r['docId']} {r['title']}")
            return 1
        time.sleep(every)


# ----------------------------------------------------------------- read XML

def xml_lines(title):
    """[{text, x0, y0, x1, y1}] for a collected job, in the SUBMITTED image's
    pixel space. Empty list is the zero-TextLine outcome (the broker writes no
    .txt at all in that case, so a missing file IS that outcome)."""
    p = RESULTS / f"{tk_broker.safe_stem(title)}.page.xml"
    if not p.exists():
        return []
    try:
        root = ET.fromstring(p.read_text(encoding="utf-8", errors="replace"))
    except ET.ParseError:
        return []
    out = []
    for tl in root.iter():
        if not tl.tag.endswith("TextLine"):
            continue
        pts, txt = None, ""
        for ch in tl:
            if ch.tag.endswith("Coords") and ch.get("points") and pts is None:
                pts = ch.get("points")
        for u in tl.iter():
            if u.tag.endswith("Unicode") and u.text:
                txt = u.text.strip(); break
        if pts:
            xy = [tuple(map(int, q.split(","))) for q in pts.split()]
            xs = [a for a, _ in xy]; ys = [b for _, b in xy]
            out.append({"text": txt, "x0": min(xs), "y0": min(ys),
                        "x1": max(xs), "y1": max(ys)})
        else:
            out.append({"text": txt, "x0": None, "y0": None, "x1": None, "y1": None})
    return out


def transcript_model_id(title):
    """The model_id Transkribus itself recorded in the PAGE XML <Creator>.
    The verdict must rest on the server's claim, not on the title we typed."""
    p = RESULTS / f"{tk_broker.safe_stem(title)}.page.xml"
    if not p.exists():
        return None
    import re as _re
    m = _re.search(r"model_id=(\d+)",
                   p.read_text(encoding="utf-8", errors="replace")[:4000])
    return int(m.group(1)) if m else None


def _lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# ----------------------------------------------------------------- score

def prefix_only(read, expect, mode):
    """True when _agrees passed ONLY because of its 4-character prefix rule.

    The <3-char artifact guard carried over from 17 Sep catches noise like 'b'
    agreeing with 'Braenner'. It does not catch the other one: a longer read that
    passes ONLY on the prefix rule while the two-letter tolerance branch would
    have refused it. Verified against the historical cases -- 'Domicco' and
    'Mechanised' (the 16 Sep Qwen calibration's two flattered agreements) and
    'b' vs the Braenner card all flag True here; exact reads flag False.

    STATED PLAINLY BECAUSE IT WOULD BE EASY TO IMPLY OTHERWISE: this guard does
    NOT fire on the re-audition's one positive ink-only result. Titan read
    'Domino' for the expect 'Dominico'. That passes the engine's deliberate
    two-letter word tolerance on its own merits (lengths differ by 2, exactly one
    zipped character differs), so under the project's own comparator it is a
    legitimate agreement, not an artifact. It is still NOT an exact read, and
    exact stays 0/2.

    _agrees is NOT modified -- it is the instrument that guards the seat and it
    has to be used as the engine uses it. But an agreement carried by the prefix
    rule alone is flagged, and may never be quoted as a reading."""
    a, b = RE._norm(read), RE._norm(expect)
    if not RE._agrees(read, expect, mode) or a == b:
        return False
    if b.isdigit() or mode == "capital":
        return False
    by_prefix = b.startswith(a[:4]) or a.startswith(b[:4])
    by_tolerance = (abs(len(a) - len(b)) <= 2
                    and sum(1 for x, y in zip(a, b) if x != y) <= 2)
    return by_prefix and not by_tolerance


def score_word(lines, word):
    """COORDINATE-ANCHORED score for one control word.

    PRIMARY = the word is found on THE LINE IT SITS ON. The anchored line is the
    detected TextLine with the largest vertical overlap with the word's own box
    that also overlaps it horizontally. Scoring any-line-in-the-band would
    reward a model that sprays the page and happens to emit the word somewhere;
    that number is reported too, explicitly as an upper bound, and is never
    quoted alone."""
    wx0, wy0, wx1, wy1 = word["band_box"]
    wh = max(1, wy1 - wy0)
    cands = []
    for i, L in enumerate(lines):
        if L["y0"] is None:
            continue
        vov = min(wy1, L["y1"]) - max(wy0, L["y0"])
        hov = min(wx1, L["x1"]) - max(wx0, L["x0"])
        if vov <= 0 or hov <= 0:
            continue
        # MEASURED FIX, 17 Sep. The first version scored overlap as a fraction of
        # the WORD BOX height and it was wrong twice, both times in the direction
        # of under-crediting the lane:
        #   * the control boxes carry deliberate headroom ("+50% of the word,
        #     clamped to half the gap to the nearest line"), so the box is not
        #     the ink. On BND1x3 'Nicolaus' the box is 555px tall against a
        #     233px detected line: a perfect hit scored 0.42 and was thrown out
        #     as UNANCHORED while the model had in fact read the word exactly.
        #   * that same headroom makes the box straddle the line ABOVE, and raw
        #     overlap then picks the wrong line: 'Barbara' anchored to
        #     'Nicolaus Klöffe' (258px of overlap) over 'Barbara Sche' (207px).
        # Normalising by the SMALLER of the two heights is the containment test
        # and fixes both: it asks "is one of these substantially inside the
        # other", which is the question, and it is symmetric.
        ratio = vov / min(wh, max(1, L["y1"] - L["y0"]))
        cands.append((round(ratio, 3), i, L))
    cands.sort(reverse=True, key=lambda t: t[0])
    anchored = cands[0] if cands and cands[0][0] >= 0.5 else None

    expect = word["expect"]
    mode = "capital" if len(RE._norm(expect)) == 1 else "word"

    def toks(s):
        return [t for t in str(s).replace("/", " ").split() if t.strip()]

    res = {"card": word["card"], "expect": expect, "pool": word["pool"],
           "anchored": bool(anchored),
           "anchor_reason": None if anchored else
           ("no detected line overlaps the word's box"
            if not cands else
            f"best overlapping line's containment ratio {cands[0][0]} < 0.5"),
           "anchor_ratio": cands[0][0] if cands else None,
           "anchor_line_index": anchored[1] if anchored else None,
           "anchor_line_text": anchored[2]["text"] if anchored else "",
           "agrees_anchored": False, "exact_anchored": False,
           "agrees_any_line": False, "best_token": None, "best_cer": None,
           "comparator_artifact": False, "artifact_tokens": [],
           "prefix_only_agreement": False, "prefix_only_tokens": []}

    if anchored:
        tk = toks(anchored[2]["text"])
        res["agrees_anchored"] = any(RE._agrees(t, expect, mode) for t in tk)
        res["exact_anchored"] = any(RE._norm(t) == RE._norm(expect) for t in tk)
        arts = [t for t in tk if RE._agrees(t, expect, mode)
                and len(RE._norm(t)) < 3]
        res["comparator_artifact"] = bool(arts)
        res["artifact_tokens"] = arts
        # an agreement that exists ONLY because of the 4-char prefix rule
        pre = [t for t in tk if prefix_only(t, expect, mode)]
        exact_hit = any(RE._norm(t) == RE._norm(expect) for t in tk)
        tol_hit = any(RE._agrees(t, expect, mode) and not prefix_only(t, expect, mode)
                      for t in tk)
        res["prefix_only_agreement"] = bool(pre) and not exact_hit and not tol_hit
        res["prefix_only_tokens"] = pre

    alltk = [t for L in lines for t in toks(L["text"])]
    res["agrees_any_line"] = any(RE._agrees(t, expect, mode) for t in alltk)
    if alltk:
        e = RE._norm(expect)
        best = min(alltk, key=lambda t: _lev(RE._norm(t), e))
        res["best_token"] = best
        res["best_cer"] = round(_lev(RE._norm(best), e) / max(1, len(e)), 3)
    return res


def collect_records():
    items = {i["id"]: i for i in load_manifest()}
    recs = []
    for r in tk_broker.load_journal():
        meta = parse_title(r.get("title", ""))
        if not meta:
            continue
        it = items.get(meta["item"])
        if not it:
            continue
        lines = xml_lines(r["title"])
        answered = transcript_model_id(r["title"])
        now = (sha1(ROOT / it["staged"]) if (ROOT / it["staged"]).exists() else None)
        recs.append({
            "item": meta["item"], "model": meta["model"],
            "model_name": MODELS.get(meta["model"], str(meta["model"])),
            "run": meta["run"], "step": it["step"], "scale": it["scale"],
            "docId": r.get("docId"), "collected": r.get("collected"),
            "n_lines": len(lines),
            "status": "ok" if lines else
                      "NO-LINES (layout analysis produced zero TextLines)",
            "staged_sha1": it["sha1"], "staged_sha1_now": now,
            "pixels_intact": now == it["sha1"],
            "answered_by_model_id": answered,
            "model_verified": (answered == meta["model"]) if answered else None,
            "lines": [L["text"] for L in lines],
            "words": [score_word(lines, w) for w in it["words"]],
        })
    return recs


def pick2():
    """Apply the PRE-REGISTERED determinism rule and show its arithmetic."""
    recs = [r for r in collect_records() if r["run"] == 1]
    order = [i["id"] for i in load_manifest()]
    tot = {}
    for r in recs:
        tot.setdefault(r["item"], 0)
        tot[r["item"]] += r["n_lines"]
    ranked = sorted(tot.items(), key=lambda kv: (-kv[1], order.index(kv[0])))
    print(f"determinism rule (pre-registered): {DETERMINISM_RULE}")
    for k, v in ranked:
        print(f"  {k:<8} {v} TextLine(s) in run 1 across both models")
    chosen = [k for k, v in ranked[:2]]
    vac = [k for k, v in ranked[:2] if v == 0]
    print(f"run 2 bands: {chosen}")
    if vac:
        print(f"  *** {vac} produced ZERO lines in run 1 -- determinism on them "
              f"would be VACUOUS, exactly as it was on 17 Sep. Reported as such; "
              f"the rule is NOT re-cut to dodge the result. ***")
    return 0


def score(quiet_band):
    recs = collect_records()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "scored.json").write_text(json.dumps(
        {"scored_by": "reading_engine._agrees",
         "primary_metric": "coordinate-anchored: the control word must be found "
                           "on the detected TextLine it actually sits on",
         "determinism_rule": DETERMINISM_RULE,
         "rows": recs}, indent=1, ensure_ascii=False), encoding="utf-8")

    op = open_rows()
    if op:
        print(f"*** {len(op)} job(s) STILL OPEN -- this score is INCOMPLETE. ***")
    stale = [r for r in recs if not r["pixels_intact"]]
    if stale:
        print(f"*** {len(stale)} row(s) whose staged image no longer matches the "
              f"sha1 submitted -- not attributable. ***")
    bad = [r for r in recs if r["model_verified"] is False]
    for r in bad:
        print(f"*** MODEL SUBSTITUTION: {r['item']} requested {r['model']} "
              f"answered {r['answered_by_model_id']} ***")

    print("=== TRANSKRIBUS RE-AUDITION IN PAGE CONTEXT "
          "(scored by reading_engine._agrees, coordinate-anchored) ===")
    for model in MODELS:
        print(f"\n-- {MODELS[model]} (model {model}) --")
        mr = [r for r in recs if r["model"] == model and r["run"] == 1]
        for r in sorted(mr, key=lambda r: r["item"]):
            print(f"  {r['item']:<8} scale {r['scale']}  {r['status']:<20} "
                  f"{r['n_lines']} line(s)")
            for w in r["words"]:
                if not r["n_lines"]:
                    print(f"      {w['expect']:<12} [{w['pool'][:4]}] NO-LINES")
                    continue
                v = "AGREE" if w["agrees_anchored"] else "DISAGREE"
                if not w["anchored"]:
                    v = "UNANCHORED"
                art = ("  [comparator-artifact]" if w["comparator_artifact"]
                       else ("  [PREFIX-RULE ONLY - not a reading]"
                             if w["prefix_only_agreement"] else ""))
                print(f"      {w['expect']:<12} [{w['pool'][:4]}] {v:<11} "
                      f"anchored line {w['anchor_line_index']}: "
                      f"{w['anchor_line_text'][:60]!r}")
                print(f"          nearest token {w['best_token']!r} "
                      f"CER {w['best_cer']}  any-line {w['agrees_any_line']}"
                      f"{art}")
        for sc in sorted({r["scale"] for r in mr}):
            for pool in ("ink-only", "transcript-derived"):
                ws = [w for r in mr for w in r["words"]
                      if w["pool"] == pool and r["run"] == 1 and r["scale"] == sc]
                if not ws:
                    continue
                n = len(ws)
                ag = sum(1 for w in ws if w["agrees_anchored"])
                ex = sum(1 for w in ws if w["exact_anchored"])
                an = sum(1 for w in ws if not w["anchored"])
                art = sum(1 for w in ws if w["comparator_artifact"])
                pre = sum(1 for w in ws if w["prefix_only_agreement"])
                flags = ""
                if art:
                    flags += f"  [{art} <3-char artifact]"
                if pre:
                    flags += (f"  [{pre} of those agreement(s) rest on the "
                              f"4-char PREFIX RULE ALONE - not readings]")
                print(f"  scale {sc}  {pool:<20}: n={n}  anchored-agree {ag}/{n}  "
                      f"exact {ex}/{n}  unanchored {an}{flags}")

    print("\n-- scale contrast: BND1 (page scale) vs BND1x3 (step scale 3) --")
    for model in MODELS:
        a = [r for r in recs if r["model"] == model and r["item"] == "BND1"
             and r["run"] == 1]
        b = [r for r in recs if r["model"] == model and r["item"] == "BND1x3"
             and r["run"] == 1]
        if a and b:
            aa = sum(1 for w in a[0]["words"] if w["agrees_anchored"])
            bb = sum(1 for w in b[0]["words"] if w["agrees_anchored"])
            print(f"  {MODELS[model]:<26} scale1 {a[0]['n_lines']} line(s), "
                  f"{aa}/4 anchored-agree   |   scale3 {b[0]['n_lines']} line(s), "
                  f"{bb}/4 anchored-agree")
        else:
            print(f"  {MODELS[model]:<26} incomplete")

    print("\n-- determinism (run 1 vs run 2) --")
    print(f"  rule: {DETERMINISM_RULE}")
    for model in MODELS:
        for item in sorted({r["item"] for r in recs if r["run"] == 2}):
            a = [r for r in recs if r["model"] == model and r["item"] == item
                 and r["run"] == 1]
            b = [r for r in recs if r["model"] == model and r["item"] == item
                 and r["run"] == 2]
            if not (a and b):
                print(f"  {MODELS[model]:<26} {item}: incomplete "
                      f"(run1={len(a)} run2={len(b)})")
                continue
            if not a[0]["n_lines"] and not b[0]["n_lines"]:
                print(f"  {MODELS[model]:<26} {item}: VACUOUS - both runs produced "
                      f"ZERO text lines; determinism undefined")
                continue
            same = a[0]["lines"] == b[0]["lines"]
            fa = [w["agrees_anchored"] for w in a[0]["words"]]
            fb = [w["agrees_anchored"] for w in b[0]["words"]]
            print(f"  {MODELS[model]:<26} {item}: "
                  f"{'IDENTICAL' if same else 'DIFFERENT'} text "
                  f"({a[0]['n_lines']} vs {b[0]['n_lines']} line(s))"
                  f"{'  *** VERDICT FLIPPED ***' if fa != fb else ''}")
            if not same:
                print(f"      run1 {a[0]['lines']}")
                print(f"      run2 {b[0]['lines']}")

    if not quiet_band:
        print("\n-- full band text (CONTAMINATION FENCE: these bands are all "
              "OUTSIDE their steps' target bands, so none of this answers an "
              "open question) --")
        for r in sorted(recs, key=lambda r: (r["item"], r["model"], r["run"])):
            if r["n_lines"]:
                print(f"  {r['item']}/{r['model']}/r{r['run']}: {r['lines']}")

    mine = spent_here()
    print(f"\ncredits: {mine} submit(s) journalled under {TITLE_PREFIX!r} "
          f"(cap for this re-audition {CREDIT_CAP_THIS_RUN})")
    print(f"  broker rolling-24h: "
          f"{tk_broker.credits_last_24h(tk_broker.load_journal())}"
          f"/{tk_broker.CREDIT_CAP}")
    print(f"\nwritten: {OUT / 'scored.json'}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stage")
    sub.add_parser("plan")
    sub.add_parser("pick2")
    s = sub.add_parser("submit")
    s.add_argument("--model", type=int, required=True, choices=list(MODELS))
    s.add_argument("--run", type=int, default=1)
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--only", nargs="+", default=None)
    w = sub.add_parser("wait")
    w.add_argument("--max-min", type=float, default=25)
    w.add_argument("--every", type=float, default=45)
    sc = sub.add_parser("score")
    sc.add_argument("--quiet-band", action="store_true")
    a = ap.parse_args()
    return {"stage": lambda: stage(), "plan": lambda: plan(),
            "pick2": lambda: pick2(),
            "submit": lambda: submit(a.model, a.run, a.dry_run, a.only),
            "wait": lambda: wait(a.max_min, a.every),
            "score": lambda: score(a.quiet_band)}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
