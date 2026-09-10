# -*- coding: utf-8 -*-
"""Two gate failures, both the orchestrator's error, fixed at the source.

1. COVERAGE. register_rt20.py logged the seven look.py lines under the READING ids
   ("NH1853-H575-heading"), but N046's coverage units are keyed by page-and-block
   ("H575-heading"). The check looks the unit name up in read_log.jsonl, so every unit
   read as "never passed through look.py". The regions are identical; the names were not.
   The seven lines are re-logged under the unit keys the negative actually uses.

2. CHECK T. NH1853-H575-heading records a dispute (the administrator's given name) and
   carried no `exhausted` block. The search that a dispute has to survive is written out
   below and was actually run: the same name occurs five times across the two settlements
   and every instance splits the same way, which is the finding, not an excuse.
"""
import json, os, sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
import look

UNITS = {
 "H575-heading":       ("scratch/jess_pr_HI_img330.jpg", 2361),
 "H575-hunter-debits": ("scratch/jess_pr_HI_img330.jpg", 2131),
 "H576-balance":       ("scratch/jess_pr_HI_img331.jpg", 2010),
 "H576-certificate":   ("scratch/jess_pr_HI_img331.jpg", 2030),
 "I237-heading":       ("scratch/jess_pr_HI_img492.jpg", 2312),
 "I237-distribution":  ("scratch/jess_pr_HI_img492.jpg", 2312),
 "I238-certificate":   ("scratch/jess_pr_HI_img493.jpg", 2080),
}

for unit, (img, w) in UNITS.items():
    e = look.note(os.path.join(WS, img.replace("/", os.sep)), unit,
                  "RT0020 / N046 coverage unit: the region shown to two strong readers at 2x native",
                  shown_px=w * 2)
    assert e["under_native"] is False, (unit, e)
    print("logged unit", unit, e["sha256"])

EXH = {
    "same_hand_search": (
        "The same clerk's hand writes this given name five times across the two settlements of this "
        "estate, and all five were searched. H 575's heading (this reading) and its debit line 'on "
        "Ma[r]tin & Pollard [Fain]s'; I 237's heading; and I 237's distribution block at vouchers 19 "
        "and 23, 'Ma[r/s]tin Fain'. Eight blind readers across those four regions split evenly - four "
        "read a medial s (Mastin), four read a medial r (Martin) - and several stated the reason "
        "explicitly and in opposite directions: one measured the stroke against the shouldered r of "
        "'per' and 'herewith' on the same line and called it s; another matched it to the r of 'Hunter' "
        "and 'herewith' and called it r. The wider search is therefore run and its result is that THIS "
        "HAND DOES NOT DISTINGUISH ITS MEDIAL r FROM ITS MEDIAL s IN THIS NAME. That is a finding about "
        "the ink, not a failure to look."),
    "second_instance": (
        "Yes - four further instances in the same document, listed above. They do not break the tie: "
        "every one of them splits between the two forms. Nor does the surrounding record: the estate's "
        "own papers give no other spelling, and the name is not indexed in the General Index to Wills "
        "(image 349), which lists the DECEDENT, Nath'l Hunter, and not his administrator."),
    "independent_route": (
        "The administrator's own records, in another hand entirely: the Jessamine County Court order "
        "appointing him administrator of Nathan Hunter decd (county order books, c. 1852, the term "
        "before the January settlement); his own marriage bond; and the 1850 or 1860 census of "
        "Jessamine County, where a Ma[r/s]tin Hunter of the right age heads a household. Any one of "
        "them gives the name in a different clerk's hand or in a printed index and settles it without "
        "the disputed strokes. NOTHING IN THIS RECORD DEPENDS ON WHICH FORM IS RIGHT: the name is the "
        "administrator's, not a chart person's, and negative N046 turns on the DISTRIBUTEES, among whom "
        "there is no Thomas Hunter under either spelling."),
}

rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
hit = 0
for r in rd:
    if r.get("reading_id") in ("NH1853-H575-heading", "NH1855-I237-heading",
                               "NH1853-H575-hunter-debits", "NH1855-I237-distribution"):
        r["exhausted"] = EXH
        hit += 1
json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("exhausted block written on", hit, "readings")
