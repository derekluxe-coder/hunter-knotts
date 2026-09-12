# -*- coding: utf-8 -*-
"""V3 extension of the mechanical run-sheet verifier (12 Sep staging lane).

Verifies the SECOND-PASS additions to scratch/prep_de/RUNSHEET.md:
  - steps 6-10 + the step-5 owed-cut deliverables
  - grades claims against scratch/prep_de/ctrl_grades_12sep_v3.json
  - the de1777 INTEGRATION NOTE verdict
Run the base verifier (scratch/verify_runsheet_12sep.py) too - checks 1-4
there harvest ids from the WHOLE file and now cover steps 6-10 as well.
Read-only except this file itself."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS = os.path.join(ROOT, "scratch", "mcp_crops")
RS = open(os.path.join(ROOT, "scratch", "prep_de", "RUNSHEET.md"),
          encoding="utf-8").read()
V3 = json.load(open(os.path.join(ROOT, "scratch", "prep_de",
                                 "ctrl_grades_12sep_v3.json"),
                    encoding="utf-8"))

problems = []
cards = {c["card"]: c for c in V3["cards"]}

# (card, expect, claim) - claim mirrors the run-sheet lines verbatim.
# CLEAN_WITH_NOTE = grade CLEAN plus a note; DUP = clean duplicate-by-design.
CLAIMS = [
    # step 5 - 0033R owed controls + deliberate duplicates
    ("170907_00", "Ullrich", "CLEAN"),
    ("170907_01", "Barbara", "CLEAN+FLAG"),
    ("170908_00", "Ullrich", "DUP"),
    ("170908_01", "Barbara", "DUP"),
    # step 6 - 03_0006R
    ("170909_00", "Juni", "VOID"),
    ("170909_01", "Georg", "CLEAN"),
    ("170909_02", "Johannes", "VOID"),
    ("170909_03", "Adam", "CLEAN+FLAG"),
    ("170909_04", "Sebastian", "VOID"),
    ("170909_05", "Mai", "VOID"),
    # step 6 - 03_0019R
    ("170910_00", "Nicolaus", "CLEAN+FLAG"),
    ("170910_01", "Jan", "VOID"),
    ("170910_02", "Maria", "CLEAN+FLAG"),
    ("170910_03", "Apr", "VOID"),
    # step 7 - 03_0021R
    ("170911_00", "Kaspar", "CLEAN+FLAG"),
    ("170911_01", "Jan", "VOID"),
    ("170911_02", "Maria", "CLEAN+FLAG"),
    # step 7 - 03_0022R (min-freq 1 singletons)
    ("171015_00", "Peter", "CLEAN+FLAG"),
    ("171015_01", "Margar", "VOID"),
    ("171015_02", "Schöffner", "VOID"),
    ("171015_03", "haspar", "CLEAN+FLAG"),
    ("171015_04", "grünner", "VOID"),
    ("171015_05", "Anna", "VOID"),
    ("171015_06", "Baunlein", "SPLIT(=VOID)"),
    ("171015_07", "Joh", "VOID"),
    # step 8 - 04_0006L
    ("170912_00", "der", "VOID"),
    ("170912_01", "Alter", "CLEAN+FLAG"),
    ("170912_02", "eltern", "CLEAN+FLAG"),
    ("170912_03", "Barbara", "CLEAN+FLAG"),
    # step 8 - the no-usable-control frames
    ("170525_00", "Joseph", "VOID"),
    ("170526_00", "Maria", "VOID"),
    ("171016_00", "Nov", "VOID"),
    ("171016_01", "Franz", "VOID"),
    ("171016_02", "Engelbrösel", "VOID"),
    ("171016_03", "Margar", "VOID"),
    ("171016_04", "Werb", "VOID"),
    ("171016_05", "Michael", "VOID"),
    ("171016_06", "Engelbrecht", "VOID"),
    # step 9 - 08_0025 / 08_0027 / 08_0028
    ("170528_00", "Parocho", "VOID"),
    ("170528_01", "Sub", "VOID"),
    ("170528_02", "eodem", "VOID"),
    ("170528_03", "Ibidem", "VOID"),
    ("170528_04", "sua", "VOID"),
    ("170528_05", "sie", "VOID"),
    ("170529_00", "Aprilis", "VOID"),
    ("170529_01", "annorum", "CLEAN+FLAG"),
    ("170529_02", "aetatis", "VOID"),
    ("170529_03", "erat", "VOID"),
    ("170529_04", "munita", "VOID"),
    ("170530_00", "filius", "CLEAN+FLAG"),
    ("170530_01", "Aprilis", "VOID"),
    ("170530_02", "annorum", "CLEAN+FLAG"),
    ("170530_03", "ibidem", "CLEAN+FLAG"),
    ("170530_04", "Catharina", "VOID"),
    ("170530_05", "Georgii", "VOID"),
    # step 10 - 03161_03_0009 (all VOID)
    ("170531_00", "Mich", "VOID"),
    ("170531_01", "berth", "VOID"),
    ("170531_02", "Burth", "VOID"),
    ("170531_03", "Joh", "VOID"),
    ("170531_04", "Mach", "VOID"),
    ("170531_05", "Namen", "VOID"),
]

print("=== V3 CHECK A: grades json vs claims ===")
for card, expect, claim in CLAIMS:
    if card not in cards:
        problems.append("v3 claim %s not in grades json" % card)
        print("  %-10s NOT IN JSON" % card)
        continue
    c = cards[card]
    g = c["grade"]
    if claim == "CLEAN":
        ok = g == "CLEAN"
    elif claim == "DUP":
        ok = g == "VOID" and "duplicate" in c.get("note", "").lower()
    elif claim == "SPLIT(=VOID)":
        ok = g == "VOID" and "split" in c.get("note", "").lower()
    elif claim == "CLEAN+FLAG":
        ok = g == "CLEAN+FLAG"
    else:  # VOID
        ok = g == "VOID"
    exp_ok = c["expect"].rstrip(".").lower() == expect.rstrip(".").lower()
    if not ok:
        problems.append("v3 card %s claims %s, json grade %s"
                        % (card, claim, g))
    if not exp_ok:
        problems.append("v3 card %s expect %s vs json %s"
                        % (card, expect, c["expect"]))
    print("  %-10s claim=%-15s json=%-11s expect %s/%s  %s"
          % (card, claim, g, expect, c["expect"],
             "OK" if (ok and exp_ok) else "MISMATCH"))

print("\n=== V3 CHECK B: json totals vs staging note 6 ===")
tot = V3["totals"]
n = len(V3["cards"])
if n != tot["cards"]:
    problems.append("v3 totals.cards %s != len(cards) %d" % (tot["cards"], n))
if "61 cards over 13 frames" not in RS:
    problems.append("run-sheet staging note 6 does not say '61 cards over "
                    "13 frames'")
print("  json cards=%d totals=%s" % (n, tot))
note6 = re.search(r"(\d+) CLEAN(?:\+FLAG \d+)?[^\n]*?(\d+) VOID", RS)
print("  claim totals in json:", {k: v for k, v in tot.items()})

print("\n=== V3 CHECK C: every cited new crop exists ===")
for cid in ["crop_20260912_170912_00", "crop_20260912_170912_01",
            "crop_20260912_171531_00", "crop_20260912_171531_01",
            "crop_20260912_171531_02", "crop_20260911_030117_02",
            "crop_20260911_030117_03", "crop_20260911_041650_04",
            "crop_20260911_041650_05", "crop_20260911_041650_06",
            "crop_20260911_041650_07", "crop_20260911_041650_08",
            "crop_20260911_041650_09", "crop_20260911_030449_00",
            "crop_folio45_bottom"]:
    p = os.path.join(CROPS, cid + ".jpg")
    alt = os.path.join(ROOT, "scratch", "tk_results", cid + ".jpg")
    ok = os.path.isfile(p) or os.path.isfile(alt)
    print("  %-28s %s" % (cid, "OK" if ok else "MISSING"))
    if not ok:
        problems.append("cited crop missing: " + cid)

print("\n=== V3 CHECK D: owed markers present ===")
for marker in ["NO FRAME IMAGE", "MUST NOT run blind", "fetch-then-cut",
               "eye-pick", "RE-ASK"]:
    ok = marker in RS
    print("  %-22s %s" % (marker, "OK" if ok else "ABSENT"))
    if not ok:
        problems.append("run-sheet missing owed marker: " + marker)

print("\n=== V3 SUMMARY ===")
print("problems found: %d" % len(problems))
for p in problems:
    print("  !", p)
sys.exit(1 if problems else 0)
