#!/usr/bin/env python3
"""build_deck.py -- cut an ENGLISH flashcard deck with VERIFIED KEYS.

WHY THIS EXISTS
    Every control card in scratch/mcp_crops is 18th-century German/Latin
    Kurrent, and tools/make_control.py cannot cut an English card at all: it
    requires scratch/tk_results/<stem>.page.xml and no English image in this
    repo has PAGE XML.  An English card stock nevertheless already exists -
    inside the reading engine's own blind folders.  This script mines it.

WHERE THE CARDS COME FROM
    scratch/vision_test/engine/runs.json holds, per run, control_specs[]:
    the exact geometry (source image, NATIVE region in source pixels, scale,
    padded-flag) of every control crop the engine cut for that run.
    The sibling scratch/vision_test/engine/<run_id>_key.json holds
    entries{} -- a dict whose control-role members carry the expect.

THE JOIN, AND HOW IT IS PROVED (this is the load-bearing step)
    reading_engine.build_blind_folder() does:

        order = [f"c{i+1}" for i in range(len(controls))]
        random.shuffle(order)                # position randomised on purpose
        for ctrl, fname in zip(controls, order):
            ...
            entries[fname] = {"role": "control", "expect": ctrl["expect"], ...}

    so entries is populated in the order of `controls`, which is the same
    order as control_specs[].  The slot NAME (c1/c2/c3) is shuffled and
    therefore is NOT the index -- sorting by slot name would mis-pair the
    expects on any run whose shuffle was not the identity.  The correct join
    is POSITIONAL against the control-role entries in key.json INSERTION
    ORDER.
    This script does not take that on faith.  For every card it re-cuts the
    crop from the source image at the recorded region/scale, saves it with
    the engine's own encoder settings (PIL JPEG quality=95), and compares the
    bytes to the archived slot file <run_id>/<slot>.jpg that the reader
    actually saw.  A byte-identical reproduction proves BOTH that the join is
    right AND that the source image on disk is bit-for-bit the one the card
    was cut from.  Cards are reported with that count; a card with zero
    verified reproductions is dropped.

THE VERIFIED-KEY BAR (stated here, and restated verbatim in deck.json)
    A card ships only if ALL of the following hold:
      1. its source document is ENGLISH (see ENGLISH_SOURCES -- an explicit
         allowlist, not a guess; anything unlisted is dropped and named);
      2. it was read by BOTH cowork-opus AND cowork-fable -- two model
         families, each reading blind in a temp dir with neutral file names;
      3. EVERY read by those two, across every run the card appears in, is
         EXACTLY equal to the expect under reading_engine._norm.  No
         majority, no tolerance, no exceptions.  The engine's own _agrees
         comparator is deliberately NOT used to set the bar, because it
         passes on a 4-character prefix and on a two-letter edit distance --
         that leniency is what 22.15(j) caught letting an imprecise expect
         through.
      4. at least one byte-identical reproduction of an archived slot file.

WHAT THIS SCRIPT IS NOT
    It registers nothing, closes no slot, spends nothing, and writes not one
    byte under record/.  It is evidence only.  The keys it ships were
    assigned by an Opus orchestrator from the ink and then reproduced BLIND
    by two model families; NONE of them carries the counted stroke
    justification rule 22.15(j) demands.  See DECK_17SEP.md.

usage:
    python scratch/flashcards/build_deck.py            # build
    python scratch/flashcards/build_deck.py --dry-run  # report, cut nothing
"""

import argparse
import collections
import datetime as dt
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(WS, "tools"))

import reading_engine as RE                      # noqa: E402  the project's own comparator
from PIL import Image, ImageDraw, ImageFont      # noqa: E402

ENG = os.path.join(WS, "scratch", "vision_test", "engine")
OUT = HERE
CARDS = os.path.join(OUT, "cards")
EYE = os.path.join(OUT, "eye")
DECK = os.path.join(OUT, "deck.json")
DEPLOY_MEDIA = os.path.join(WS, "deploy", "main", "media")

# ---- the deck's one uniform magnification -------------------------------
# The engine cut these same regions at scale 2, 3, 4, 6 and 8 depending on
# the session.  A deck that mixes magnifications measures the cut as much as
# the model, so every card is re-cut at ONE scale.
DECK_SCALE = 4
JPEG_QUALITY = 100
JPEG_SUBSAMPLING = 0

# ---- language filter ----------------------------------------------------
# Hard exclusions first: these two trees are the 18th-century German/Latin
# Kurrent stock (Matricula parish frames and the crops cut from them).
EXCLUDE_SUBSTR = ("/matricula/", "/mcp_crops/")

# Then an explicit allowlist.  A source that is neither excluded nor listed
# is NOT shipped -- it is reported as unclassified.  Silence is not English.
ENGLISH_SOURCES = {
    "scratch/jess_pr_FG_img184.jpg":   "Jessamine Co. KY probate book F/G f.184 (1840 administration account)",
    "scratch/jess_pr_FG_img185.jpg":   "Jessamine Co. KY probate book F/G f.185 (1840 account close)",
    "scratch/jess_pr_FG_img489.jpg":   "Jessamine Co. KY probate book F/G f.489 (1846 entry)",
    "scratch/jess_pr_FG_img490.jpg":   "Jessamine Co. KY probate book F/G f.490 (1846 account close)",
    "scratch/jess_pr_FG_img644.jpg":   "Jessamine Co. KY probate book F/G f.644 (1848 will)",
    "scratch/jess_pr_HI_img087.jpg":   "Jessamine Co. KY probate book H/I f.087 (1850 account)",
    "scratch/jess_pr_HI_img204.jpg":   "Jessamine Co. KY probate book H/I f.204 (1851 account)",
    "scratch/jess_pr_HI_img205.jpg":   "Jessamine Co. KY probate book H/I f.205 (1851 certificate)",
    "scratch/jess_pr_HI_img330.jpg":   "Jessamine Co. KY probate book H/I f.330 (1854 account)",
    "scratch/jess_pr_HI_img331.jpg":   "Jessamine Co. KY probate book H/I f.331 (1855 certificate)",
    "scratch/jess_pr_HI_img493.jpg":   "Jessamine Co. KY probate book H/I f.493 (1855 distribution)",
    "scratch/n11/knotts_1880_rush.jpg": "1880 US census, Rush Co. IN (English census schedule)",
    "scratch/n11/mary_hunter_will_1857.jpg": "Mary Hunter will, 1857 (English)",
    "scratch/n4/n1950_alexandria_ed4877_s22.jpg": "1950 US census, Alexandria, Madison Co. IN",
    "scratch/n4/n1950_monroe_ed4884_s32.jpg": "1950 US census, Monroe Twp, Madison Co. IN",
    "scratch/n4_1908_birth_cert_frederick_earle_kilgore.jpg": "1908 Indiana birth certificate",
    "scratch/n4_1910_census_alexandria_w3_madison_kilgore.jpg": "1910 US census, Alexandria W3, Madison Co. IN",
    "scratch/rt21/elmer_dc1937.jpg":   "1937 Indiana death certificate",
    "scratch/rt23/cen1900_pipecreek_leer.jpg": "1900 US census, Pipe Creek Twp IN",
    "scratch/rt25/henry_o_moore_dc1907.jpg": "1907 Indiana death certificate",
    "scratch/rt26/rush_marriage_1871.jpg": "1871 Rush Co. IN marriage record/return",
    "snap/main/media/157_1917_Martha_E_Hunter_death_certificate.jpg":
        "1917 Indiana death certificate (registered record image 157)",
    "snap/main/media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg":
        "1900 US census, Monroe Twp, Madison Co. IN (registered record image 351)",
    # scratch/n3/ctl*_x2/_x3.jpg are ALREADY-CUT English word crops used as
    # source images for a re-cut.  They are English, and they are listed, but
    # note below that ctl357_mosier_x2.jpg carries expect 'Michael' -- a
    # filename/expect mismatch in the upstream data.  They are single-run
    # cards and none of them reaches the two-family bar anyway.
    "scratch/n3/ctl356_milligan_x2.jpg":  "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl356_milligan_x3.jpg":  "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl356_priscilla_x2.jpg": "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl356_priscilla_x3.jpg": "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl357_michael_x3.jpg":   "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl357_morrill_x2.jpg":   "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl357_morrill_x3.jpg":   "pre-cut English word crop (n3 control stock)",
    "scratch/n3/ctl357_mosier_x2.jpg":    "pre-cut English word crop (n3 control stock)",
}

TWO_FAMILIES = ("cowork-opus", "cowork-fable")

# ---- EYES ON -------------------------------------------------------------
# 17 Sep 2026. Every one of the shipped cards was viewed at contact-sheet
# resolution and the cards below were then viewed at FULL eye-strip
# resolution.  Only the cards listed here have been looked at properly; every
# other card carries eyes_on = null, which means NOT YET CLEARED, not "fine".
# The contact-sheet pass is not good enough on its own: it called fcad3d269c88
# clean and the full-resolution picture showed a clipped neighbouring line
# across the top.  The picture is the verdict (22.20(5), 22.22(5)).
EYES_ON = {
    "fc273b67967b": ("CLEAN", "single word, complete; only verso bleed-through and a "
                              "small mark in the bottom margin"),
    "fc5103055257": ("CLEAN", "single word, complete; a grey rectangular scan-tile "
                              "artifact in the lower right does not touch the word"),
    "fc6f14d6dcc3": ("CLEAN", "single word, complete; the printed dotted rule runs "
                              "under the baseline and does not cut the hand"),
    "fc60515c3ac1": ("CLEAN", "single word, complete; a printed column rule at the "
                              "left, clear of the word"),
    "fc5918886a9c": ("CLEAN", "word complete; the heavy bottom edge (B 0.843) is the "
                              "printed rule, not mutilation"),
    "fcde4c1e7b72": ("CLEAN", "word complete; the heavy bottom and left edges "
                              "(B 1.000, L 0.968) are printed rules, not mutilation - "
                              "the metric screamed and the picture cleared it"),
    "fc56ee1eb6aa": ("CLEAN", "word complete; right edge 1.000 is the printed column "
                              "rule"),
    "fccee67b2401": ("MINOR", "word complete; a fragment of the NEXT line's ascenders "
                              "intrudes at the bottom edge"),
    "fcdc90f1f8b2": ("MINOR", "word complete, but a fragment of the line above "
                              "intrudes at the top left and the descenders sit on the "
                              "printed rule"),
    "fc4acf8da36d": ("MINOR", "figures complete, and all four edges measure 0.000 - "
                              "yet a ghosted printed caption sits directly under the "
                              "digits. Exactly the shape 22.22(5) warns about; cleared "
                              "here only because the picture agrees, not because the "
                              "metric was clean"),
    "fc0a4ee748f7": ("WRONG TASK CLASS",
                     "complete, but this is PRINTED copperplate body text from the "
                     "form, not handwriting. Scoring a model on it measures OCR of "
                     "engraved type, not palaeography. The g descender is also shaved "
                     "by the bottom edge"),
    "fcad3d269c88": ("NOT CLEAN",
                     "a clipped line of neighbouring writing runs across the top of "
                     "the crop (T 0.322). My contact-sheet pass called this card clean "
                     "and was WRONG; the full-resolution picture corrected it"),
    "fc8e9bad14c5": ("MUTILATED",
                     "the M ascender is sliced by the top edge (T 0.303) and the "
                     "terminal e is cut by the right edge (R 0.659). Still readable as "
                     "Male, but the card does not contain the whole word"),
    "fce58ca6ade1": ("CONTEXT LEAK",
                     "the printed form captions COUNTY (above) and INCORPORATED PLACE "
                     "OR (below) are inside the crop, plus a clipped handwritten line "
                     "at the top. A model that can read print is handed the field class "
                     "for free, so a correct answer here does not prove it read the hand"),
}

# Observed at contact-sheet resolution only (NOT individually confirmed at full
# resolution unless they also appear in EYES_ON): cards whose crop contains a
# printed form caption naming the field.
PRINTED_LABEL_SUSPECTS = ["fcf1718ef83f", "fc95b56c414d", "fce58ca6ade1",
                          "fc798fee1c37", "fc6a95d99b89", "fcdc4a0e7b5d",
                          "fc9d0bf48a6a", "fc1162320a2d", "fc4acf8da36d",
                          "fcb956f266f1"]
# Cards whose ink is PRINTED copperplate, not handwriting.
PRINTED_TYPE_CARDS = ["fc0a4ee748f7", "fcb7975ca2aa"]

KEY_PROVENANCE = (
    "The expect on this card was assigned by an Opus orchestrator reading the "
    "ink in the reading engine (rule 22.15(a): the eye assigns the expect), "
    "and was then reproduced INDEPENDENTLY AND BLIND by two different model "
    "families -- cowork-opus and cowork-fable -- each of which saw only a "
    "magnified crop in a temp folder with neutral file names (c1/c2/c3.jpg, "
    "position randomised) and never saw the expect, the target question's "
    "answer, or each other's reply. No OCR/HTR engine (Transkribus, Qwen, "
    "GLM, Tesseract) contributed to this key at any point, so scoring those "
    "engines against it is not circular. WHAT THIS IS NOT: rule 22.15(j) "
    "requires a COUNTED stroke justification written into the manifest at cut "
    "time -- minim count, ascenders, closed bowls. These cards predate that "
    "rule and NONE of them has it. Two-family blind reproduction is strong "
    "corroboration; it is not the artifact 22.15(j) demands."
)


# ------------------------------------------------------------------ helpers
def norm_path(p):
    return (p or "").replace("\\", "/")


def rel_to_ws(p):
    """Recorded paths are a mix of relative and absolute.  Return a
    workspace-relative POSIX path when the file is inside the workspace."""
    q = norm_path(p)
    ws = norm_path(WS)
    if q.lower().startswith(ws.lower() + "/"):
        return q[len(ws) + 1:]
    return q


def abs_src(p):
    q = norm_path(p)
    if os.path.isabs(q):
        return os.path.normpath(q)
    return os.path.normpath(os.path.join(WS, q))


def sha256_file(path, _cache={}):
    key = os.path.normcase(os.path.abspath(path))
    if key not in _cache:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        _cache[key] = h.hexdigest()
    return _cache[key]


def sha1_bytes(b):
    return hashlib.sha1(b).hexdigest()


def engine_cut(src_path, region, scale):
    """Reproduce reading_engine.local_crop EXACTLY (same clamping, same
    LANCZOS resample), returning a PIL image.  The engine pads regions in
    place BEFORE recording them, so control_specs[].region is already the
    region actually read and must NOT be padded again."""
    im = Image.open(src_path)
    if region:
        x, y, w, h = region
        x, y = max(0, int(x)), max(0, int(y))
        w, h = min(int(w), im.width - x), min(int(h), im.height - y)
        im = im.crop((x, y, x + w, y + h))
    if scale and scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    return im


def measure(img):
    """Card metrics.

    EDGE-INK IS A SCREEN, NEVER THE VERDICT.  On 17 Sep 2026 (NEXT_SESSION.md
    22.22(5)) a candidate measured the CLEANEST of four -- right edge 0.2%,
    top 3.8% -- and the picture showed a mutilated fragment with its
    ascenders and baseline sliced off: the 6px sample bands had landed in the
    gaps between strokes.  That was the fourth time a freshly written image
    metric disagreed with a picture and the picture won (22.15(j), 22.20(5),
    22.22(5)).  These numbers are recorded so a card can be SCREENED; a card
    is cleared by looking at eye/<card_id>.jpg, not by reading this dict.

    Threshold is this card's OWN median grey minus 60 -- a global threshold
    reads parchment texture as ink on a mostly-blank card (22.20(5))."""
    import statistics
    g = img.convert("L")
    w, h = g.size
    px = list(g.getdata())
    med = statistics.median(px)
    thr = med - 60
    rows = [px[i * w:(i + 1) * w] for i in range(h)]
    band = min(6, h, w)

    def frac(cells):
        cells = list(cells)
        return round(sum(1 for v in cells if v < thr) / len(cells), 6) if cells else None

    top = frac(v for r in rows[:band] for v in r)
    bottom = frac(v for r in rows[-band:] for v in r)
    left = frac(v for r in rows for v in r[:band])
    right = frac(v for r in rows for v in r[-band:])

    # 17 Sep, added after LOOKING at all 57 cards: most of these crops are
    # PADDED BANDS, not isolated words -- reading_engine.fetch_crop's default
    # pad is max(14, 35% of the short side), and on a close-ruled probate page
    # that swallows the line above and the line below (the same defect class
    # 22.20 recorded for --pad). A card with more than one ink band is
    # AMBIGUOUS for a model that is only told "read the word": it has to pick.
    # Row-band count is a SCREEN like everything else here; the eye decides.
    row_ink = [sum(1 for v in r if v < thr) / float(w) for r in rows]
    inked = [f > 0.02 for f in row_ink]
    runs = []
    i = 0
    while i < h:
        if inked[i]:
            j = i
            while j + 1 < h and inked[j + 1]:
                j += 1
            runs.append([i, j])
            i = j + 1
        else:
            i += 1
    gap = max(2, int(h * 0.04))
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= gap:
            merged[-1][1] = r[1]
        else:
            merged.append(list(r))
    bands = [r for r in merged if (r[1] - r[0] + 1) >= max(3, int(h * 0.05))]
    return {
        "card_px": [w, h],
        "median_grey": med,
        "ink_threshold": thr,
        "edge_band_px": band,
        "edge_band_native_px": round(band / DECK_SCALE, 2),
        "edge_ink_fraction": {"top": top, "bottom": bottom, "left": left, "right": right},
        "ink_fraction": round(sum(1 for v in px if v < thr) / len(px), 6),
        "text_line_bands": len(bands),
        "text_line_bands_note": ("horizontal ink bands in the card. >1 means the crop "
                                 "carries a neighbouring line as well as the keyed word, "
                                 "so the instruction given to a model under test must say "
                                 "WHICH word to read or the card is ambiguous. SCREEN ONLY."),
        "metric_status": ("SCREEN ONLY -- known unreliable on its own; "
                          "17 Sep 2026 (22.22(5)) a card measured cleanest of four "
                          "and the picture showed a mutilated fragment. The picture "
                          "is the verdict (22.20(5)); look at eye/<card_id>.jpg."),
    }


def load_font(size):
    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    try:
        return ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


# ------------------------------------------------------------------ mining
def mine(report):
    runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
    report["runs_total"] = len(runs)
    cards = collections.OrderedDict()
    seen_sources = collections.Counter()
    excluded_sources = collections.Counter()
    unclassified = collections.Counter()
    stats = collections.Counter()

    for r in runs:
        specs = r.get("control_specs") or []
        if not specs:
            stats["runs_without_control_specs"] += 1
            continue
        kp = os.path.join(ENG, r["run_id"] + "_key.json")
        if not os.path.exists(kp):
            stats["runs_missing_key_json"] += 1
            continue
        key = json.load(open(kp, encoding="utf-8"))
        ctrls = [(f, e) for f, e in key.get("entries", {}).items()
                 if e.get("role") == "control"]
        if len(ctrls) != len(specs):
            stats["runs_spec_key_length_mismatch"] += 1
            continue
        stats["runs_joined"] += 1
        reads = r.get("control_readings") or {}
        # POSITIONAL join -- see the module docstring.  Slot names are shuffled.
        for spec, (slot, entry) in zip(specs, ctrls):
            src_rel = rel_to_ws(spec.get("image") or "")
            if not src_rel:
                stats["specs_iiif_no_local_image"] += 1
                continue
            low = "/" + src_rel.lower()
            if any(x in low for x in EXCLUDE_SUBSTR):
                excluded_sources[src_rel] += 1
                stats["specs_excluded_german_latin"] += 1
                continue
            if src_rel not in ENGLISH_SOURCES:
                unclassified[src_rel] += 1
                stats["specs_unclassified_source"] += 1
                continue
            seen_sources[src_rel] += 1
            stats["specs_english"] += 1
            ck = (src_rel, tuple(spec.get("region") or []), entry["expect"])
            c = cards.setdefault(ck, {
                "source_rel": src_rel,
                "region_native": list(spec.get("region") or []),
                "expect": entry["expect"],
                "mode": entry.get("mode", "word"),
                "control_name": entry.get("name"),
                "recorded_scales": set(),
                "region_is_padded": set(),
                "reads": [],
            })
            c["recorded_scales"].add(spec.get("scale"))
            c["region_is_padded"].add(bool(spec.get("padded")))
            c["reads"].append({
                "reader": r["reader"],
                "run_id": r["run_id"],
                "slot": slot,
                "read": reads.get(slot),
                "run_status": r.get("status"),
                "recorded_scale": spec.get("scale"),
                "archived_crop": os.path.join(ENG, r["run_id"], slot + ".jpg"),
            })
    report["mine_stats"] = dict(stats)
    report["english_sources_used"] = dict(seen_sources)
    report["excluded_german_latin_sources"] = dict(excluded_sources)
    report["unclassified_sources_dropped"] = dict(unclassified)
    return cards


def aggregate(cards):
    """Per card: who read it, verbatim, how many exact, how many _agrees."""
    for ck, c in cards.items():
        expect = c["expect"]
        mode = c["mode"]
        by_reader = collections.OrderedDict()
        n_exact = n_agrees = n_null = 0
        for rd in c["reads"]:
            txt = rd["read"]
            ex = (txt is not None) and (RE._norm(txt) == RE._norm(expect))
            ag = (txt is not None) and RE._agrees(txt, expect, mode)
            rd["exact"] = ex
            rd["agrees"] = ag
            n_exact += bool(ex)
            n_agrees += bool(ag)
            n_null += (txt is None)
            by_reader.setdefault(rd["reader"], []).append(
                {"run_id": rd["run_id"], "slot": rd["slot"], "read": txt,
                 "exact": ex, "agrees": ag, "run_status": rd["run_status"]})
        c["readers"] = sorted(by_reader)
        c["reads_by_reader"] = by_reader
        c["n_reads"] = len(c["reads"])
        c["n_exact"] = n_exact
        c["n_agrees"] = n_agrees
        c["n_unreadable_slots"] = n_null
    return cards


def apply_bar(cards):
    kept, dropped = collections.OrderedDict(), []
    for ck, c in cards.items():
        readers = set(c["readers"])
        missing = [f for f in TWO_FAMILIES if f not in readers]
        if missing:
            dropped.append({"expect": c["expect"], "source": c["source_rel"],
                            "region": c["region_native"],
                            "reason": "not read by both families; missing " + ",".join(missing),
                            "readers": c["readers"], "n_reads": c["n_reads"]})
            continue
        fam_reads = [rd for rd in c["reads"] if rd["reader"] in TWO_FAMILIES]
        if any(rd["read"] is None for rd in fam_reads):
            dropped.append({"expect": c["expect"], "source": c["source_rel"],
                            "region": c["region_native"],
                            "reason": "a family run produced no parseable read for this slot",
                            "readers": c["readers"], "n_reads": c["n_reads"]})
            continue
        bad = [rd for rd in fam_reads if not rd["exact"]]
        if bad:
            dropped.append({
                "expect": c["expect"], "source": c["source_rel"],
                "region": c["region_native"],
                "reason": "not EXACT on every family read",
                "readers": c["readers"], "n_reads": c["n_reads"],
                "disagreeing_reads": [{"reader": b["reader"], "run_id": b["run_id"],
                                       "read": b["read"],
                                       "agrees_under_engine": b["agrees"]} for b in bad],
            })
            continue
        kept[ck] = c
    return kept, dropped


def deploy_twin_index():
    idx = {}
    if not os.path.isdir(DEPLOY_MEDIA):
        return idx
    for name in sorted(os.listdir(DEPLOY_MEDIA)):
        p = os.path.join(DEPLOY_MEDIA, name)
        if os.path.isfile(p):
            idx.setdefault(sha256_file(p), []).append("deploy/main/media/" + name)
    return idx


def verify_and_cut(cards, twins, dry_run, report):
    """Fresh cut + byte-identical provenance proof against the archived crops
    the readers actually saw.  The old c1/c2/c3.jpg files are NEVER reused as
    the deck card -- they are only the thing the reproduction is checked
    against."""
    out = []
    if not dry_run:
        os.makedirs(CARDS, exist_ok=True)
        os.makedirs(EYE, exist_ok=True)
    font_big = load_font(34)
    font_small = load_font(20)
    prov_fail = []

    for ck, c in cards.items():
        src = abs_src(c["source_rel"])
        if not os.path.exists(src):
            prov_fail.append({"source": c["source_rel"], "expect": c["expect"],
                              "reason": "source image not on disk"})
            continue
        src_sha = sha256_file(src)
        region = c["region_native"]

        # --- provenance: reproduce the archived crop byte-for-byte ---------
        checked = matched = 0
        mismatch = []
        for rd in c["reads"]:
            old = rd["archived_crop"]
            if not os.path.exists(old):
                continue
            checked += 1
            buf = io.BytesIO()
            engine_cut(src, region, rd["recorded_scale"] or 1).save(
                buf, "JPEG", quality=95)
            same = sha1_bytes(buf.getvalue()) == sha1_bytes(open(old, "rb").read())
            if same:
                matched += 1
            else:
                mismatch.append({"run_id": rd["run_id"], "slot": rd["slot"]})
        if matched == 0:
            prov_fail.append({
                "source": c["source_rel"], "expect": c["expect"], "region": region,
                "reason": ("no byte-identical reproduction of any archived slot crop "
                           f"({checked} archived crop(s) checked)")})
            continue

        card_id = "fc" + hashlib.sha1(
            ("|".join([c["source_rel"], ",".join(str(v) for v in region),
                       c["expect"]])).encode("utf-8")).hexdigest()[:10]

        img = engine_cut(src, region, DECK_SCALE)
        card_path = os.path.join(CARDS, card_id + ".jpg")
        if not dry_run:
            img.save(card_path, "JPEG", quality=JPEG_QUALITY,
                     subsampling=JPEG_SUBSAMPLING)
            card_sha1 = sha1_bytes(open(card_path, "rb").read())
        else:
            b = io.BytesIO()
            img.save(b, "JPEG", quality=JPEG_QUALITY, subsampling=JPEG_SUBSAMPLING)
            card_sha1 = sha1_bytes(b.getvalue())

        m = measure(img)
        srcs = {"recorded_path": c["source_rel"], "absolute_path": src.replace("\\", "/")}
        tw = [t for t in twins.get(src_sha, []) if t != c["source_rel"]]
        if tw:
            srcs["byte_identical_copies"] = tw

        rec = {
            "card_id": card_id,
            "expect": c["expect"],
            "compare_mode": c["mode"],
            "control_name_at_cut_time": c["control_name"],
            "source": srcs,
            "source_document": ENGLISH_SOURCES.get(c["source_rel"]),
            "source_sha256": src_sha,
            "region_native": region,
            "region_is_already_padded": sorted(c["region_is_padded"]),
            "deck_scale": DECK_SCALE,
            "recorded_scales_across_runs": sorted(x for x in c["recorded_scales"] if x),
            "card_file": "cards/" + card_id + ".jpg",
            "card_sha1": card_sha1,
            "card_jpeg": {"quality": JPEG_QUALITY, "subsampling": JPEG_SUBSAMPLING,
                          "resample": "LANCZOS", "recut_fresh": True,
                          "reused_old_crop": False},
            "eye_file": "eye/" + card_id + ".jpg",
            "provenance_check": {
                "method": ("re-cut from the source at the recorded region and the "
                           "RECORDED scale with the engine's own encoder settings "
                           "(PIL JPEG quality=95), compared byte-for-byte to the "
                           "archived blind-folder crop the reader saw"),
                "archived_crops_checked": checked,
                "byte_identical": matched,
                "mismatched": mismatch,
                "proves": ("the source image on disk is bit-for-bit the one this card "
                           "was cut from, AND the positional spec<->key join is correct"),
            },
            "reads": {rdr: v for rdr, v in c["reads_by_reader"].items()},
            "read_counts": {"total_reads": c["n_reads"],
                            "exact_norm_equality": c["n_exact"],
                            "engine_agrees": c["n_agrees"],
                            "unparseable": c["n_unreadable_slots"],
                            "readers": c["readers"]},
            "ink": m,
            "eyes_on": ({"verdict": EYES_ON[card_id][0], "note": EYES_ON[card_id][1],
                         "reviewed_at": "full eye-strip resolution, 17 Sep 2026"}
                        if card_id in EYES_ON else None),
            "printed_form_label_in_crop": card_id in PRINTED_LABEL_SUSPECTS,
            "ink_is_printed_type_not_handwriting": card_id in PRINTED_TYPE_CARDS,
            "key_provenance": KEY_PROVENANCE,
        }
        out.append(rec)

        if not dry_run:
            render_eye(img, rec, font_big, font_small)

    report["provenance_dropped"] = prov_fail
    out.sort(key=lambda r: (r["source"]["recorded_path"], r["region_native"]))
    return out


def render_eye(card_img, rec, font_big, font_small):
    """A contact strip a human can actually look at.

    KEY-BEARING: the expect is printed on it.  eye/ is for the auditor.
    cards/ is what a model under test may see, and carries no answer -- not
    in the pixels and not in the file name (ids are opaque hashes, because
    reading_engine learned on 13 Sep that a descriptive folder name is
    injected context that leaks the answer)."""
    scale_to = 1.0
    max_w = 1600
    if card_img.width > max_w:
        scale_to = max_w / card_img.width
    view = card_img.convert("RGB")
    if scale_to != 1.0:
        view = view.resize((int(view.width * scale_to), int(view.height * scale_to)),
                           Image.LANCZOS)
    pad, head = 24, 96
    e = rec["ink"]["edge_ink_fraction"]
    line1 = f"{rec['card_id']}   expect: {rec['expect']}"
    line2 = (f"{rec['source']['recorded_path']}  region {rec['region_native']}  "
             f"x{rec['deck_scale']}  {rec['ink']['card_px'][0]}x{rec['ink']['card_px'][1]}px   "
             f"edge-ink T{e['top']:.3f} B{e['bottom']:.3f} L{e['left']:.3f} R{e['right']:.3f} "
             f"(SCREEN ONLY)")
    line3 = "KEY-BEARING contact strip - auditor only. Never show eye/ to a model under test."

    def textw(s, f):
        probe = ImageDraw.Draw(Image.new("RGB", (4, 4)))
        try:
            b = probe.textbbox((0, 0), s, font=f)
            return b[2] - b[0]
        except Exception:
            return len(s) * 10

    # 17 Sep: the header used to be clipped on narrow cards (the '16' card is
    # 240px wide and its source path ran off the edge). The strip is now sized
    # to the WIDER of the picture and the caption, so nothing is ever cut off.
    W = max(view.width, textw(line1, font_big), textw(line2, font_small),
            textw(line3, font_small)) + pad * 2
    H = view.height + head + pad * 2 + 30
    strip = Image.new("RGB", (W, H), (245, 245, 245))
    d = ImageDraw.Draw(strip)
    d.text((pad, 14), line1, font=font_big, fill=(10, 10, 10))
    d.text((pad, 58), line2, font=font_small, fill=(70, 70, 70))
    # magenta frame: any edge mutilation shows against it instantly
    box = (pad - 2, head - 2, pad + view.width + 1, head + view.height + 1)
    d.rectangle(box, outline=(220, 0, 160), width=2)
    strip.paste(view, (pad, head))
    d.text((pad, head + view.height + 12), line3, font=font_small, fill=(150, 0, 0))
    strip.save(os.path.join(EYE, rec["card_id"] + ".jpg"), "JPEG", quality=92)


# ------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true",
                    help="mine, join, verify and measure, but write nothing")
    a = ap.parse_args()

    report = {}
    cards = mine(report)
    cards = aggregate(cards)
    report["distinct_english_cards"] = len(cards)
    kept, dropped = apply_bar(cards)
    report["passed_key_bar"] = len(kept)
    report["dropped"] = dropped

    twins = deploy_twin_index()
    recs = verify_and_cut(kept, twins, a.dry_run, report)

    drop_reasons = collections.Counter()
    for d in dropped:
        drop_reasons[d["reason"].split(";")[0]] += 1
    for d in report["provenance_dropped"]:
        drop_reasons["provenance: " + d["reason"].split("(")[0].strip()] += 1

    deck = {
        "built": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "built_by": "scratch/flashcards/build_deck.py",
        "what_this_is": (
            "An ENGLISH flashcard deck for auditioning cheap model lanes. Every "
            "card is a magnified crop of a word or figure from an English "
            "genealogical document, with an expect whose provenance is stated on "
            "every card. It is EVIDENCE ONLY: it registers nothing, closes no "
            "slot, and nothing under record/ was written to build it."),
        "verified_key_bar": {
            "1_language": ("source document is English; scratch/matricula/** and "
                           "scratch/mcp_crops/** (18th-c German/Latin Kurrent) are "
                           "excluded by path, and any source not on the explicit "
                           "ENGLISH_SOURCES allowlist is dropped rather than guessed"),
            "2_two_families": "read by BOTH cowork-opus AND cowork-fable, blind",
            "3_exact_every_read": ("EVERY read by those two families, across every run "
                                   "the card appears in, equals the expect under "
                                   "reading_engine._norm. No majority rule, no "
                                   "tolerance, no exceptions. reading_engine._agrees "
                                   "is NOT used to set the bar because it passes on a "
                                   "4-character prefix and on <=2 letter edits"),
            "4_provenance": ("at least one archived blind-folder crop reproduced "
                             "BYTE-IDENTICALLY from the source image on disk"),
        },
        "deck_scale": DECK_SCALE,
        "jpeg": {"quality": JPEG_QUALITY, "subsampling": JPEG_SUBSAMPLING},
        "counts": {
            "runs_in_ledger": report["runs_total"],
            "runs_joined": report["mine_stats"].get("runs_joined", 0),
            "control_crops_english": report["mine_stats"].get("specs_english", 0),
            "control_crops_excluded_german_latin":
                report["mine_stats"].get("specs_excluded_german_latin", 0),
            "control_crops_unclassified_source":
                report["mine_stats"].get("specs_unclassified_source", 0),
            "distinct_english_cards_after_dedup": report["distinct_english_cards"],
            "passed_key_bar": len(kept),
            "shipped_after_provenance_check": len(recs),
            "dropped_total": len(dropped) + len(report["provenance_dropped"]),
            "dropped_by_reason": dict(drop_reasons),
        },
        "dedup": ("cards are deduplicated by (source image, native region, expect); "
                  "the same card was re-cut across many runs and every run's read is "
                  "aggregated onto the single card"),
        "join_note": (
            "control_specs[] is joined POSITIONALLY to the control-role entries of "
            "<run_id>_key.json in INSERTION ORDER. reading_engine.build_blind_folder "
            "shuffles the slot NAMES (c1/c2/c3) on purpose, so sorting by slot name "
            "mis-pairs expects. The join is proved per card by byte-identical "
            "reproduction of the archived slot crop."),
        "edge_ink_note": (
            "Edge-ink is recorded as a SCREEN and is never the verdict. On 17 Sep 2026 "
            "(NEXT_SESSION.md 22.22(5)) a candidate measured the cleanest of four -- "
            "right edge 0.2%, top 3.8% -- and the picture showed a mutilated fragment "
            "with its ascenders and baseline sliced off, because the 6px sample bands "
            "landed in the gaps between strokes. Fourth time a fresh image metric "
            "disagreed with a picture and the picture won. Look at eye/<card_id>.jpg."),
        "eyes_on_review": {
            "reviewer": "the orchestrator that ran build_deck.py, 17 Sep 2026, one pass",
            "coverage": (f"all {len(recs)} shipped cards viewed at contact-sheet "
                         f"resolution; {sum(1 for r in recs if r['eyes_on'])} of them "
                         f"also viewed at full eye-strip resolution. A card with "
                         f"eyes_on = null is NOT CLEARED, it is merely unreviewed"),
            "why_the_coarse_pass_is_not_enough": (
                "the contact-sheet pass called fcad3d269c88 ('Office') clean; at full "
                "resolution a clipped line of neighbouring writing runs across the top "
                "of that crop. Fifth instance of this project's recurring pattern."),
            "the_band_problem": (
                "these crops are PADDED BANDS, not isolated words. "
                "reading_engine.fetch_crop's default pad is max(14, 35% of the short "
                "side), which on a close-ruled probate page swallows the line above and "
                "the line below. Most cards therefore contain at least one other "
                "legible word, and the expect names only one of them. ANY MODEL UNDER "
                "TEST MUST BE TOLD WHICH WORD TO READ or the card is ambiguous and a "
                "wrong answer may be a wrong choice rather than a wrong reading."),
            "text_line_band_metric_verdict": (
                "MEASURED AND FOUND UNRELIABLE, reported anyway because suppressing it "
                "would hide the failure. The row-band count says 1 band for "
                "fce8b21a0dff, fc95b56c414d and fce58ca6ade1, and the pictures show two "
                "to four lines in each: ruled lines and touching descenders merge "
                "everything into one run. Use it as a weak positive signal only (bands>1 "
                "is real evidence of a neighbour; bands==1 proves nothing)."),
            "printed_form_label_in_crop": PRINTED_LABEL_SUSPECTS,
            "printed_form_label_note": (
                "the crop contains a printed caption naming the field (STATE, COUNTY, "
                "INCORPORATED PLACE OR TOWN, E.D. NUMBER). A model that can read print "
                "is handed the answer's CLASS, so a correct read on these cards is weak "
                "evidence about its handwriting ability."),
            "ink_is_printed_type_not_handwriting": PRINTED_TYPE_CARDS,
            "printed_type_note": (
                "these two cards are engraved copperplate body text from the 1871 "
                "marriage form, not a hand. They measure OCR of printed type. Keep them "
                "in a separate pool or drop them."),
        },
        "privacy": ("No DNA kit number, no match email and no eKit identifier appears "
                    "in this deck or in any card. The deck is document ink only."),
        "sources": {"english_used": report["english_sources_used"],
                    "excluded_german_latin": report["excluded_german_latin_sources"],
                    "unclassified_dropped": report["unclassified_sources_dropped"]},
        "dropped_cards": dropped,
        "dropped_on_provenance": report["provenance_dropped"],
        "cards": recs,
    }

    if not a.dry_run:
        with open(DECK, "w", encoding="utf-8") as fh:
            json.dump(deck, fh, indent=1, ensure_ascii=False)

    c = deck["counts"]
    print("=== ENGLISH FLASHCARD DECK ===" + ("  [DRY RUN]" if a.dry_run else ""))
    print(f"  runs in ledger                 : {c['runs_in_ledger']}")
    print(f"  runs joined (specs<->key)      : {c['runs_joined']}")
    print(f"  English control crops seen     : {c['control_crops_english']}")
    print(f"  excluded (German/Latin Kurrent): {c['control_crops_excluded_german_latin']}")
    print(f"  dropped, source unclassified   : {c['control_crops_unclassified_source']}")
    print(f"  distinct cards after dedup     : {c['distinct_english_cards_after_dedup']}")
    print(f"  passed the verified-key bar    : {c['passed_key_bar']}")
    print(f"  SHIPPED (after provenance)     : {c['shipped_after_provenance_check']}")
    print(f"  dropped, total                 : {c['dropped_total']}")
    for k, v in sorted(drop_reasons.items()):
        print(f"      {v:3d}  {k}")
    tw = sum(1 for r in recs if r["source"].get("byte_identical_copies"))
    print(f"  cards whose source has a byte-identical twin under deploy/main/media: {tw}")
    bad = [r for r in recs if r["provenance_check"]["mismatched"]]
    print(f"  cards with ANY mismatched archived reproduction: {len(bad)}")
    if not a.dry_run:
        print(f"  written: {DECK}")
        print(f"           {CARDS}\\<card_id>.jpg   ({len(recs)} answer-free cards)")
        print(f"           {EYE}\\<card_id>.jpg     ({len(recs)} KEY-BEARING strips)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
