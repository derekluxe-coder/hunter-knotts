# -*- coding: utf-8 -*-
"""Line 71 of the 1900 sheet - Joseph Kilgore - registered once its second strong
reader landed.  It was deliberately left out of the first pass because check Q had
only one vote for it; the caption said so and now has to be corrected, which is the
whole point of writing the owed thing down rather than rounding it off.

Both readers bracketed letters and both were right to. cowork-opus overturned its own
first impression of the birth year ("1898") by measuring per-digit ink-width profiles
and by the census arithmetic, and left the last three letters of the surname bracketed
because the pen ran dry there AND because the name was in its injected context - it
said so and refused to complete it. That is the behaviour the blind protocol exists for.
"""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
import crop
import look

M377 = ("media/377_1900_census_Pipe_Creek_Madison_IN_ED106_sheet13_Leer_household_"
        "Kilgore_stepsons.jpg")
REG = [440, 1966, 1140, 56]
W, H = 3702, 3680

NOTE = (
 "Line 71. Both strong readers, controls passed, agreed on every value. THE SURNAME IS "
 "WRITTEN OUT ON THIS LINE - it is the line that establishes the ditto rule line 72 "
 "carries - and both readers bracketed part of it rather than complete it: cowork-fable "
 "bracketed the fourth letter (g against c) and cowork-opus decided that letter by "
 "MEASURING sub-baseline descender ink (grey 94-100 in the rows below the rule against "
 "225-247 for blank paper) but then bracketed the last three letters, because the pen ran "
 "dry across them and because the name was in its injected start-up context and it would "
 "not silently complete a primed name. cowork-opus also overturned its own first reading "
 "of the birth year from 1898 to 1878 on per-digit ink-width profiles plus the census "
 "arithmetic (age 21 at a June birthday on a 1 June 1900 census day), and reported the "
 "correction rather than the conclusion. A SECOND KILGORE STEP-SON: Elmer is not an only "
 "child of his mother's first marriage. CONTEXT LEAK DECLARED: the surname was in the "
 "readers' injected start-up context (commit bcb9e9e); 'Step-son', the month, the year and "
 "the age were not.")


def main():
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"),
                          encoding="utf-8"))
    readers = {r["reader"] for r in runs
               if r.get("target_id") == "rt23-line71-joseph"
               and r.get("status") == "OK" and r.get("controls_ok")}
    assert {"cowork-opus", "cowork-fable"} <= readers, readers
    look.note(os.path.join(WS, "scratch", "rt23", "cen1900_pipecreek_leer.jpg"),
              "RT23-377-line71-joseph",
              "blind-read region, shown to two strong readers at 2x native",
              shown_px=REG[2] * 2)
    x, y, w, h = REG
    crop.record(M377, (x / W, y / H, (x + w) / W, (y + h) / H), 2,
                "Kil[g]ore Joseph | Step-son | W | M | June | 1878 | 21 | S",
                "RT23-377-line71-joseph", note=NOTE, hand="handwritten",
                engine_targets=["rt23-line71-joseph"])
    print("readings.json: +RT23-377-line71-joseph")

    src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    for s in src:
        if s.get("id") == M377:
            s["caption"] = s["caption"].replace(
                "At registration three of the four - lines 67, 68 and 72, which "
                "are the lines this record turns on - had BOTH votes recorded and passing: "
                "6 runs, 18 controls, 18 passed, none void. Line 71 (Joseph Kilgore) had "
                "cowork-fable passing and its cowork-opus run still in flight; it is NOT "
                "registered as a reading here and is carried in the transcription below as "
                "the orchestrator's read, with the second vote owed.",
                "All four lines have BOTH votes recorded and passing: 8 runs, 24 controls, "
                "24 passed, none void. Line 71 (Joseph Kilgore) was registered last, after "
                "its second reader landed; its caption said so while the vote was owed.")
    json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print("sources.json: media/377 caption corrected")

    ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
    for e in ev:
        if e.get("event_id") == "E0322":
            e["note"] = e["note"].replace(
                "read by one strong reader so far, the second vote owed, and therefore not "
                "registered as a reading",
                "read blind by both strong readers, controls passed, agreed "
                "(RT23-377-line71-joseph)")
    json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print("events.json: E0322 note corrected")


if __name__ == "__main__":
    main()
