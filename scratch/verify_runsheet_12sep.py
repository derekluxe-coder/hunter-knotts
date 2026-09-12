# -*- coding: utf-8 -*-
"""Mechanical verification of scratch/prep_de/RUNSHEET.md against disk + grades json.
Checks 1-6 of the verification request. Read-only except this file itself."""
import os, re, json, glob, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS_DIR = os.path.join(ROOT, "scratch", "mcp_crops")
RS_PATH = os.path.join(ROOT, "scratch", "prep_de", "RUNSHEET.md")
HO_PATH = os.path.join(ROOT, "scratch", "prep_de", "HANDOFF.md")
GRADES_PATH = os.path.join(ROOT, "scratch", "prep_de", "ctrl_grades_12sep_v2.json")

rs = open(RS_PATH, encoding="utf-8").read()
ho = open(HO_PATH, encoding="utf-8").read()
grades = json.load(open(GRADES_PATH, encoding="utf-8"))

problems = []
notes = []

# ---------------------------------------------------------------- bullet split
def bullets(text):
    """Split md into bullets: a bullet starts at a line beginning with '- ' or
    '  - '; continuation lines append. '## ' lines reset to empty."""
    out = []
    cur = None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = None
            out.append(("", line))
            continue
        if line.startswith("- ") or line.startswith("  - "):
            cur = [line]
            out.append(("b", cur))
        elif cur is not None:
            cur.append(line)
        else:
            out.append(("", line))
    return [("\n".join(b) if isinstance(b, list) else b) for tag, b in out]

BULLETS = bullets(rs)

# ------------------------------------------------- 1+2: crop & ctrl id harvest
crop_ids = set()          # ids without .jpg
ctrl_ids = set()
unresolved_shorthand = []

RE_CROP_RANGE = re.compile(r"(crop_\d{8}_\d{6})_(\d{2})\.\.(\d{2})")
RE_CROP_SLASH = re.compile(r"(crop_\d{8}_\d{6})_(\d{2})((?:/\d{2})+)")
RE_CROP_FULL  = re.compile(r"(crop_\d{8}_\d{6})(?:_(\d{2}))?(?:\.jpg)?(?![\d])")
RE_CTRL_FULL  = re.compile(r"(ctrl_\d{8}_\d{6})_(\d{2})")
RE_CTRL_BARE_BATCH = re.compile(r"`(\d{6})_(\d{2})`")
RE_BARE_NN = re.compile(r"`_(\d{2})`")

def expand_range(base, a, b):
    return [f"{base}_{i:02d}" for i in range(int(a), int(b) + 1)]

for b in BULLETS:
    # ranges + slash lists first, then plain ids, with matched spans removed
    work = b
    consumed = []
    for m in RE_CROP_RANGE.finditer(b):
        crop_ids.update(expand_range(m.group(1), m.group(2), m.group(3)))
        consumed.append(m.span())
    for m in RE_CROP_SLASH.finditer(b):
        base = m.group(1)
        crop_ids.add(f"{base}_{m.group(2)}")
        for s in m.group(3).split("/")[1:]:
            crop_ids.add(f"{base}_{s}")
        consumed.append(m.span())
    # mask consumed spans so plain regexes don't re-capture partial ids
    work = "".join((" " * (e - s)) if any(s <= i < e for s, e in consumed) else b[s]
                   for i in range(len(b)) for s, e in [(i, i + 1)])
    work = list(b)
    for s, e in consumed:
        for i in range(s, e):
            work[i] = " "
    work = "".join(work)

    last_full = None   # (kind, date, batch) for shorthand attribution
    pos = 0
    tokens = []  # (pos, kind, match)
    for m in RE_CROP_FULL.finditer(work):
        tokens.append((m.start(), "crop", m))
    for m in RE_CTRL_FULL.finditer(work):
        tokens.append((m.start(), "ctrl", m))
    for m in RE_CTRL_BARE_BATCH.finditer(work):
        tokens.append((m.start(), "ctrlbare", m))
    for m in RE_BARE_NN.finditer(work):
        tokens.append((m.start(), "nn", m))
    tokens.sort(key=lambda t: t[0])

    for pos, kind, m in tokens:
        if kind == "crop":
            base, suf = m.group(1), m.group(2)
            crop_ids.add(base + (f"_{suf}" if suf else ""))
            last_full = ("crop", base)
        elif kind == "ctrl":
            ctrl_ids.add(f"{m.group(1)}_{m.group(2)}")
            last_full = ("ctrl", m.group(1))
        elif kind == "ctrlbare":
            batch, nn = m.group(1), m.group(2)
            if last_full and last_full[0] == "ctrl" and last_full[1].endswith(batch):
                ctrl_ids.add(f"{last_full[1]}_{nn}")
            else:
                # fall back to disk: find ctrl_YYYYMMDD_<batch>_<nn>.jpg
                hits = [os.path.basename(p) for p in glob.glob(os.path.join(CROPS_DIR, f"ctrl_*_{batch}_{nn}.jpg"))]
                if hits:
                    ctrl_ids.add(hits[0][:-4])
                else:
                    unresolved_shorthand.append(("ctrlbare", m.group(0), b[:60]))
        elif kind == "nn":
            nn = m.group(1)
            if last_full:
                crop_ids.add(f"{last_full[1]}_{nn}") if last_full[0] == "crop" else None
                if last_full[0] == "crop":
                    pass
                else:
                    ctrl_ids.add(f"{last_full[1]}_{nn}")
            else:
                unresolved_shorthand.append(("_nn", m.group(0), b[:60]))

# clean: drop crop ids that are actually ctrl-shaped etc.
crop_ids = {c for c in crop_ids if c.startswith("crop_")}

print("=== CROP IDS CITED IN RUNSHEET (%d) ===" % len(crop_ids))
for c in sorted(crop_ids):
    print(" ", c)
print()
print("=== CTRL IDS CITED IN RUNSHEET (%d) ===" % len(ctrl_ids))
for c in sorted(ctrl_ids):
    print(" ", c)
print()
if unresolved_shorthand:
    print("UNRESOLVED SHORTHAND TOKENS:", unresolved_shorthand)

# ---------------------------------------------------------------- existence
def check_dir(kind, ids):
    missing, present = [], []
    for i in sorted(ids):
        p = os.path.join(CROPS_DIR, i + ".jpg")
        (present if os.path.isfile(p) else missing).append(i)
    return present, missing

crop_present, crop_missing = check_dir("crop", crop_ids)
ctrl_present, ctrl_missing = check_dir("ctrl", ctrl_ids)

print("\n=== CHECK 1: crops on disk ===")
print("present: %d / %d" % (len(crop_present), len(crop_ids)))
if crop_missing:
    print("MISSING CROPS:")
    for c in crop_missing:
        print("  -", c)
print("\n=== CHECK 2: control cards on disk ===")
print("present: %d / %d" % (len(ctrl_present), len(ctrl_ids)))
if ctrl_missing:
    print("MISSING CONTROLS:")
    for c in ctrl_missing:
        print("  -", c)

# RUNSHEET's own OWED/expected-missing markers
OWED_CROPS = ["crop_20260911_021447_00", "crop_20260911_021447_01"]  # 6l 021447 series, marked OWED re-cut
print("\nOWED-marked (expected missing, not problems):")
for c in OWED_CROPS:
    print("  %-30s on disk: %s" % (c, os.path.isfile(os.path.join(CROPS_DIR, c + ".jpg"))))
print("  03168_01_0033R control cards (OWED cut): control filenames carry no frame stem;")
man = os.path.join(CROPS_DIR, "manifest.jsonl")
if os.path.isfile(man):
    m0033 = [l for l in open(man, encoding="utf-8") if "0033" in l and "ctrl" in l.lower()]
    print("    manifest.jsonl ctrl entries mentioning 0033: %d" % len(m0033))

# ------------------------------------------------------------- 3: frame paths
frame_paths = re.findall(r"scratch[/\\](?:matricula|calibration)[/\\][\w.\-]+\.jpg", rs)
frame_paths = sorted(set(p.replace("\\", "/") for p in frame_paths))
print("\n=== CHECK 3: frame paths cited ===")
for p in frame_paths:
    full = os.path.join(ROOT, p.replace("/", os.sep))
    print("  %-55s %s" % (p, "OK" if os.path.isfile(full) else "MISSING"))
    if not os.path.isfile(full):
        problems.append("frame missing: " + p)

# uncited-path frames named in step 5 (informational)
for stem in ["03168_01_0013", "03168_01_0017", "03168_01_0033R"]:
    hits = []
    for d in ("matricula", "calibration"):
        if os.path.isfile(os.path.join(ROOT, "scratch", d, stem + ".jpg")):
            hits.append("scratch/" + d + "/" + stem + ".jpg")
    print("  (no path cited) %-18s found at: %s" % (stem, hits or "NOWHERE"))

# ------------------------------------------------------------ 4: tk_results
read_expect = [
    "216_folio97_1777.txt", "216_folio97_1777.page.xml",
    "225_folio43_1779.txt", "225_folio43_1779.page.xml",
    "03168_03_0009R.txt", "03168_03_0009R_titan.txt",
    "03168_03_0019L.txt",
    "03161_03_0018.txt", "03161_03_0018_deathindex.txt",
    "03161_03_0019.txt", "03161_03_0019_deathindex7783.txt",
    "03168_01_0013.txt", "03168_01_0017.txt", "03168_01_0033R.txt",
]
tk_dir = os.path.join(ROOT, "scratch", "tk_results")
explicit_tk = sorted(set(re.findall(r"scratch[/\\]tk_results[/\\][\w.\-]+", rs)))
print("\n=== CHECK 4: reads cited ===")
for p in explicit_tk:
    full = os.path.join(ROOT, p.replace("/", os.sep))
    ok = os.path.isfile(full)
    print("  (explicit) %-50s %s" % (p.replace("\\", "/"), "OK" if ok else "MISSING"))
    if not ok:
        problems.append("read missing: " + p)
for f in read_expect:
    ok = os.path.isfile(os.path.join(tk_dir, f))
    tag = "OK" if ok else "MISSING"
    print("  (stem/variant) %-50s %s" % (f, tag))
    if not ok:
        problems.append("read missing: " + f)

# ------------------------------------------------------- 5: grades vs claims
# Claims read off RUNSHEET.md, with exact quote fragments.
CLAIMS = [
    # step 3 (0009R)
    ("ctrl_20260912_153106_00", "Nicolaus",  "CLEAN",          "expect~`Nicolaus` — CLEAN"),
    ("ctrl_20260912_153106_01", "Hofmann",   "CLEAN",          "expect~`Hofmann` — CLEAN"),
    ("ctrl_20260912_153106_02", "Klöffel",   "CLEAN",          "expect~`Klöffel` — CLEAN"),
    ("ctrl_20260912_153106_03", "Brunner",   "CLEAN+FLAG",     "expect~`Brunner` — CLEAN but FLAGGED"),
    # step 4 (0019L)
    ("ctrl_20260912_153108_00", "Eltern",    "CLEAN",          "`Eltern` — CLEAN"),
    ("ctrl_20260912_153108_01", "Alter",     "CLEAN",          "`Alter` — CLEAN"),
    ("ctrl_20260912_153108_02", "Name",      "CLEAN",          "`Name` — CLEAN"),
    ("ctrl_20260912_153108_03", "Brunner",   "CLEAN+FLAG",     "`Brunner` — CLEAN but FLAGGED"),
    ("ctrl_20260912_153108_04", "Johannes",  "CLEAN",          "`Johannes` — CLEAN"),
    ("ctrl_20260912_153108_05", "Nicolaus",  "CLEAN",          "`Nicolaus` — CLEAN"),
    ("ctrl_20260912_153108_07", "Mohr",      "CLEAN",          "`Mohr` — CLEAN"),
    ("ctrl_20260912_153108_06", "der",       "VOID",           "`153108_06` 'der' — VOID"),
    # step 5, 0013
    ("ctrl_20260912_153048_00", "Maria",      "CLEAN", "`ctrl_20260912_153048_00` Maria"),
    ("ctrl_20260912_153048_01", "Georg",      "CLEAN", "`_01` Georg"),
    ("ctrl_20260912_153048_02", "Hepp",       "CLEAN", "`_02` Hepp"),
    ("ctrl_20260912_153048_03", "Elisabetha", "CLEAN", "`_03` Elisabetha"),
    ("ctrl_20260912_153048_04", "Hofmann",    "CLEAN", "`_04` Hofmann"),
    ("ctrl_20260912_153048_05", "Nicolaus",   "CLEAN", "`_05` Nicolaus"),
    ("ctrl_20260912_153048_07", "Katharina",  "CLEAN", "`_07` Katharina — all CLEAN"),
    ("ctrl_20260912_153048_06", "Kath.",      "VOID",  "`_06` 'Kath.' VOID"),
    # step 5, 0017
    ("ctrl_20260912_153050_00", "Jacob",     "CLEAN", "`ctrl_20260912_153050_00` Jacob"),
    ("ctrl_20260912_153050_01", "Katharina", "CLEAN", "`_01` Katharina"),
    ("ctrl_20260912_153050_02", "Jaeger",    "CLEAN", "`_02` Jaeger — CLEAN"),
    # step 5, 0005
    ("ctrl_20260912_153053_01", "Johann",    "CLEAN", "`ctrl_20260912_153053_01` Johann"),
    ("ctrl_20260912_153053_02", "Kaspar",    "CLEAN", "`_02` Kaspar"),
    ("ctrl_20260912_153053_04", "Anna",      "CLEAN", "`_04` Anna"),
    ("ctrl_20260912_153053_05", "Bauer",     "CLEAN", "`_05` Bauer (faint initial B — eye-confirm)"),
    ("ctrl_20260912_153053_06", "Eva",       "CLEAN", "`_06` Eva"),
    ("ctrl_20260912_153053_07", "Johannes",  "CLEAN", "`_07` Johannes — CLEAN"),
    ("ctrl_20260912_153053_00", "Marg",      "CLEAN_WITH_NOTE", "`_00` 'Marg' CLEAN-with-note"),
    ("ctrl_20260912_153053_03", "Bulheller", "VOID",  "`_03` Bulheller VOID"),
    # step 5, 0018
    ("ctrl_20260912_153055_03", "Gehling",   "CLEAN", "`ctrl_20260912_153055_03` Gehling — CLEAN"),
    # step 5, 0019
    ("ctrl_20260912_153104_04", "Jakob",     "CLEAN", "`ctrl_20260912_153104_04` Jakob"),
    ("ctrl_20260912_153104_07", "Adam",      "CLEAN", "`_07` Adam — CLEAN"),
    ("ctrl_20260912_153104_02", "Johannes",  "SPLIT(=VOID)", "`_02` Johannes and `_06` Mai carry SPLIT grades (panel CLEAN, chair VOID"),
    ("ctrl_20260912_153104_06", "Mai",       "SPLIT(=VOID)", "— treat both as unavailable"),
]

jcards = {c["card"]: c for c in grades["cards"]}
def jkey(full_id):
    # ctrl_20260912_153048_00 -> json card id "153048_00"
    parts = full_id.split("_")
    return parts[-2] + "_" + parts[-1]
print("\n=== CHECK 5: RUNSHEET grade claims vs ctrl_grades_12sep_v2.json ===")
grade_mismatch = []
for card, expect_word, claim, quote in CLAIMS:
    key = jkey(card)
    if key not in jcards:
        grade_mismatch.append((card, "claimed in RUNSHEET but NOT in grades json", claim, ""))
        print("  %-28s NOT IN JSON (claim: %s)" % (key, claim))
        continue
    j = jcards[key]
    jg = j["grade"]
    ok = True
    if claim == "CLEAN":
        ok = (jg == "CLEAN")
    elif claim == "VOID":
        ok = (jg == "VOID")
    elif claim == "CLEAN+FLAG":
        ok = (jg == "CLEAN+FLAG")
    elif claim == "CLEAN_WITH_NOTE":
        ok = (jg == "CLEAN" and j.get("note"))
    elif claim == "SPLIT(=VOID)":
        ok = (jg == "VOID" and "SPLIT" in j.get("note", ""))
    exp_ok = (j["expect"].rstrip(".") == expect_word.rstrip("."))
    status = "OK" if (ok and exp_ok) else ("GRADE-MISMATCH" if not ok else "EXPECT-MISMATCH")
    if not ok:
        grade_mismatch.append((card, claim, jg, quote))
    if not exp_ok:
        grade_mismatch.append((card, "expect " + expect_word, "json expect " + j["expect"], quote))
    print("  %-28s claim=%-15s json=%-12s expect %s/%s  %s" % (card.replace("ctrl_20260912_", ""), claim, jg, expect_word, j["expect"], status))

# RUNSHEET also asserts 0018 has exactly ONE clean and 0019's other cards VOID
one8 = [c for c in grades["cards"] if c["card"].startswith("153055")]
clean18 = [c for c in one8 if c["grade"].startswith("CLEAN")]
print("\n  RUNSHEET claim '0018: Gehling is THE ONLY clean control, rest VOID': json 153055 batch = %d cards, clean=%s" % (len(one8), [c['card'] for c in clean18]))
one9 = [c for c in grades["cards"] if c["card"].startswith("153104")]
print("  RUNSHEET claim '0019: rest VOID besides Jakob/Adam': 153104 batch VOID cards = %s" % [c['card'] for c in one9 if c['grade'] == 'VOID'])

# staging note 2 summary: "49 cards -> 31 CLEAN, 18 VOID, 0 FRAGMENT"
from collections import Counter
cnt = Counter(c["grade"] for c in grades["cards"])
print("\n  RUNSHEET STAGING NOTE 2 claims: 49 cards -> 31 CLEAN, 18 VOID, 0 FRAGMENT")
print("  json actual: %d cards -> %s" % (len(grades["cards"]), dict(cnt)))
if cnt["CLEAN"] + cnt["CLEAN+FLAG"] == 31 and cnt["VOID"] == 18:
    notes.append("RUNSHEET staging note says '31 CLEAN' but json says 29 CLEAN + 2 CLEAN+FLAG; 31 only holds if the 2 FLAG cards are folded into CLEAN, and the FLAG category is omitted from the note.")
    print("  -> '31 CLEAN' only reconciles if CLEAN+FLAG (2) is folded into CLEAN; json reports them as a separate category. Flagging as a presentational mismatch.")
else:
    print("  -> counts do NOT reconcile")
if cnt["FRAGMENT"] if "FRAGMENT" in cnt else 0:
    notes.append("json contains FRAGMENT grades but RUNSHEET says 0 FRAGMENT")

# --------------------------------------------------- 6: HANDOFF addendum counts
print("\n=== CHECK 6: HANDOFF 'CONTROLS, 12 Sep second pass' vs grades json ===")
sec = ho.split("### CONTROLS, 12 Sep second pass")[1].split("### (b) DEAD")[0]
claim_49 = re.search(r"V2 CUTS \+ GRADES \((\d+) cards", sec)
print("  addendum claims total cards: %s ; json totals: %s" % (claim_49.group(1) if claim_49 else "?", grades["totals"]))
print("  json recomputed: cards=%d CLEAN=%d CLEAN+FLAG=%d VOID=%d" % (len(grades["cards"]), cnt["CLEAN"], cnt["CLEAN+FLAG"], cnt["VOID"]))
expected = (49, 29, 2, 18)
actual = (len(grades["cards"]), cnt["CLEAN"], cnt["CLEAN+FLAG"], cnt["VOID"])
print("  requested counts (49,29,2,18) match json: %s" % (expected == actual))
if claim_49 and int(claim_49.group(1)) != len(grades["cards"]):
    problems.append("HANDOFF addendum claims %s cards but json has %d" % (claim_49.group(1), len(grades["cards"])))
if expected != actual:
    problems.append("json totals %s do not equal the requested counts %s" % (actual, expected))

# per-frame claims in the addendum -> card-level claims (batch_nn -> claim label)
ADDENDUM_CARDS = [
    ("153048_00", "CLEAN"), ("153048_01", "CLEAN"), ("153048_02", "CLEAN"),
    ("153048_03", "CLEAN"), ("153048_04", "CLEAN"), ("153048_05", "CLEAN"),
    ("153048_07", "CLEAN"), ("153048_06", "VOID"),
    ("153050_00", "CLEAN"), ("153050_01", "CLEAN"), ("153050_02", "CLEAN"),
    ("153053_01", "CLEAN"), ("153053_02", "CLEAN"), ("153053_04", "CLEAN"),
    ("153053_05", "CLEAN"), ("153053_06", "CLEAN"), ("153053_07", "CLEAN"),
    ("153053_00", "CLEAN_WITH_NOTE"), ("153053_03", "VOID"),
    ("153055_03", "CLEAN"),  # + claim "everything else VOID" in this batch, checked below
    ("153104_04", "CLEAN"), ("153104_07", "CLEAN"),
    ("153104_02", "SPLIT(=VOID)"), ("153104_06", "SPLIT(=VOID)"),
    ("153106_00", "CLEAN"), ("153106_01", "CLEAN"), ("153106_02", "CLEAN"),
    ("153106_03", "CLEAN+FLAG"),
    ("153108_00", "CLEAN"), ("153108_01", "CLEAN"), ("153108_02", "CLEAN"),
    ("153108_04", "CLEAN"), ("153108_05", "CLEAN"), ("153108_07", "CLEAN"),
    ("153108_03", "CLEAN+FLAG"), ("153108_06", "VOID"),
]
for key, claim in ADDENDUM_CARDS:
    if key not in jcards:
        problems.append("HANDOFF addendum names card %s which is not in grades json" % key)
        print("  %-12s NOT IN JSON (%s)" % (key, claim))
        continue
    jg = jcards[key]["grade"]
    ok = {"CLEAN": jg == "CLEAN", "VOID": jg == "VOID",
          "CLEAN+FLAG": jg == "CLEAN+FLAG",
          "CLEAN_WITH_NOTE": jg == "CLEAN" and bool(jcards[key].get("note")),
          "SPLIT(=VOID)": jg == "VOID" and "SPLIT" in jcards[key].get("note", "")}[claim]
    print("  %-12s claim=%-15s json=%-12s %s" % (key, claim, jg, "OK" if ok else "MISMATCH"))
    if not ok:
        problems.append("HANDOFF addendum card %s claims %s but json grade is %s" % (key, claim, jg))

# 0018 claim "Everything else VOID": all non-Gehling 153055 cards must be VOID
rest18 = [c for c in grades["cards"] if c["card"].startswith("153055") and c["card"] != "153055_03"]
bad18 = [c["card"] for c in rest18 if c["grade"] != "VOID"]
print("  addendum 0018 claim 'everything else VOID': %d other cards, non-VOID: %s %s" % (len(rest18), bad18, "OK" if not bad18 else "MISMATCH"))
if bad18:
    problems.append("HANDOFF addendum 0018 'everything else VOID' false for %s" % bad18)

# completeness: cards in json never enumerated anywhere in the addendum
mentioned = {k for k, _ in ADDENDUM_CARDS}
unmentioned = [c["card"] + ":" + c["grade"] for c in grades["cards"] if c["card"] not in mentioned]
print("  cards in json not named by an addendum per-frame line: %s" % (unmentioned or "none"))
if unmentioned:
    notes.append("HANDOFF addendum per-frame lines never name %s (all VOID, frame 03161_03_0019); the 49-card total includes them." % unmentioned)

# ------------------------------------------------------------------- summary
print("\n=== SUMMARY ===")
print("problems found: %d" % len(problems))
for p in problems:
    print("  !", p)
print("notes:")
for n in notes:
    print("  -", n)
if grade_mismatch:
    print("grade mismatches detail:")
    for g in grade_mismatch:
        print("  !", g)
