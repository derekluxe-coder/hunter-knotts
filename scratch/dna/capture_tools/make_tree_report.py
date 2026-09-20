"""make_tree_report — turn the two captured target trees into a readable findings file."""
import collections
import json
import os
import sys

REPO = r"C:\users\derek\hunter-knotts"
sys.path.insert(0, os.path.join(REPO, "scratch", "dna", "capture_tools"))

lines = []
w = lines.append
w("# TARGET TREES — what the two rare-Y men's uploaded GEDCOMs actually contain")
w("")
w("Captured 20 Sep 2026 via POST /GEDCOM/gen_search2.php through the live authenticated")
w("Tier-1 session. Route and its measured rules: scratch/dna/capture_tools/gm_tree_pull.py.")
w("")
w("**What these are, and are not.** Both are USER-UPLOADED GEDCOMs — member trees. Under the")
w("project constitution a member tree settles nothing: it can name a document to go and look")
w("for, and nothing more. Nothing below is a link, a conclusion, or a candidate for the chart.")
w("Living people render as HIDDEN by GEDmatch's privacy rule; that is expected, not a gap.")
w("")
w("**Coverage is a SEARCH SWEEP, not an export.** The form requires a last name, so the sweep")
w("covers exactly the chart surnames listed below. A full alphabet enumeration was started and")
w("had to be abandoned — see COVERAGE LIMITS, which is load-bearing.")
w("")

TREES = [
    ("6214816", "*RIC — A898205, 39.2 cM, Y = R-M167 (Derek's own terminal branch)"),
    ("8014119", "*LE — XB1752725, 20.8 cM, Y = R-M167 (same terminal branch)"),
]

for ged, who in TREES:
    path = os.path.join(REPO, "dna", "gedmatch", "TREE_" + ged + "_20260920.json")
    d = json.load(open(path, encoding="utf-8"))
    named = [p for p in d["people"] if not p["living_hidden"]]
    hit = set(d["terms_with_hits"])
    allt = set(d["terms_searched"])
    w("")
    w("## GEDCOM " + ged + " — " + who)
    w("")
    w("- individuals returned: **%d** (%d named, %d living/HIDDEN)"
      % (d["individuals_total"], d["individuals_named"], d["individuals_living_hidden"]))
    w("- chart surnames PRESENT (%d): %s" % (len(hit), ", ".join(sorted(hit))))
    absent = sorted(allt - hit)
    w("- chart surnames ABSENT from this tree (%d): %s" % (len(absent), ", ".join(absent)))
    w("")
    by = collections.defaultdict(list)
    for p in named:
        nm = (p["name"] or "").strip()
        by[nm.split()[-1] if nm else "?"].append(p)
    w("### Named (deceased) individuals, by surname")
    w("")
    for sur in sorted(by, key=lambda s: (-len(by[s]), s)):
        ppl = by[sur]
        w("**%s** — %d" % (sur, len(ppl)))
        shown = sorted(ppl, key=lambda r: (r["birth"] or "zzz"))
        for p in shown[:6]:
            b = (p["birth"] or "?").strip()
            dd = (p["death"] or "?").strip()
            w("  - `%s` %s — b. %s · d. %s" % (p["ref_id"], p["name"], b[:60], dd[:45]))
        if len(ppl) > 6:
            w("  - …and %d more in the JSON" % (len(ppl) - 6))
        w("")

w("")
w("## What this bears on, stated as evidence and nothing more")
w("")
w("1. **HUNTER is present in GEDCOM 6214816 — and every Hunter in it is HIDDEN (living).**")
w("   The Hunter search returns rows, so the surname really is in the rare-Y man's tree, but")
w("   GEDmatch's privacy rule masks all of them. Which Hunter line they descend from is not")
w("   readable from the tree. The approved letter to RIC is the route, and it is now drafted.")
w("2. **CARTWRIGHT is absent from both trees.** The mother-line wall surname (Bathsheba")
w("   Cartwright) returns 'No matches' in each. That bounds nothing about the record — these")
w("   are two strangers' trees — but neither tree offers a Cartwright shortcut.")
w("3. **The overlapping surnames sit in the wrong places to be Derek's lines.** The Moore")
w("   cluster (94 named) is Salem/Windsor New England and Quebec; the Walkers are Ontario,")
w("   Scotland and Connecticut; Phebe Jones runs New York to Aylmer, Ontario. The record's")
w("   Moore, Walker and Jones lines are Kentucky/Indiana. A shared surname in a member tree at")
w("   a different place and time is the 'same name is not same person' trap this record has")
w("   already been caught by twice. None of these is a lead until a document says otherwise.")
w("4. **GEDCOM 8014119 is a small English tree** — Bermondsey/Southwark London James family,")
w("   Shropshire Jones, Devon Norman. No American colonial or Kentucky content at all. Its")
w("   value to the L001 father-line question is the Y branch its owner carries, not its paper.")
w("")
w("## COVERAGE LIMITS — read before trusting any absence above")
w("")
w("- **An absence here means 'not found by this surname sweep', NOT 'not in the tree'.** The")
w("  form requires a last name, so there is no way to enumerate a GEDCOM wholesale.")
w("- **KNOTT WAS NEVER SEARCHED.** A bug in the term cleaner turned the chart surname")
w("  `Knott(s)` into `Knott(s` and the alphabetic filter then dropped it silently. Only")
w("  `Knotts` was searched, and prefix matching means `Knotts` cannot find `Knott`. This")
w("  matters: a prior capture found `I5856 Robert Knott, b. ~1850 Ontario, d. 1930` inside")
w("  GEDCOM 6214816 (dna/gedmatch/RIC_TREE_MORE_SURNAMES.json). The cleaner is fixed and now")
w("  emits both forms; `Knott` is the one outstanding term.")
w("- **The full alphabet enumeration was abandoned after HTTP 403.** GEDmatch's bot detection")
w("  blocked the account site-wide partway through. The 107 two-letter prefixes attempted")
w("  after the block all returned 403 and were initially banked as `rows: 0` — a refusal")
w("  recorded as an absence. Those 107 poisoned records were deleted from the checkpoint so a")
w("  resume re-tries them. Full account: scratch/INFRASTRUCTURE_DEBTS.md, DEBT-09.")
w("- **Parent/child links are NOT in this capture.** The search rows carry name, birth and")
w("  death; FATHER:/MOTHER: survive in only 68 of 624 raw rows because the result table splits")
w("  them across cells. The proper route is POST /GEDCOM/individual_detail.php with id_family")
w("  + id_ged, which returns Father, Mother, Union with and Children per person. That walk is")
w("  excavated and ready but was not run — the 403 landed first.")

out = os.path.join(REPO, "dna", "gedmatch", "TARGET_TREES_20260920.md")
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("wrote", out, len("\n".join(lines)), "chars")
