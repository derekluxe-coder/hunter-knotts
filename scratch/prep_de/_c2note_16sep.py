"""Record the 16 Sep control-candidate survey into certify_steps.json.

Notes only - no control is added, no expect is stamped, no eye-confirmation
is claimed. The point is that the next session does not re-cut the same four
rejects.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic

PATH = "scratch/prep_de/certify_steps.json"

NOTE = (
    "16 Sep, ATTENDED SURVEY - NO CARD STAMPED, the step still needs its "
    "second control. Four candidates were cut from THIS frame and all four "
    "were rejected ON MEASUREMENT, so do not re-cut them: "
    "(a) left column y1526-1650 - the place name is TWO TOKENS with a 5px "
    "gap (ink runs x1503-1612 w109 and x1617-1777 w160). Both tokens = a "
    "multi-word card, which is VOID by the single-word rule; one token = a "
    "FRAGMENT of a compound place name, which is the exact defect that "
    "retired ctrl_20260913_220934_05 ('henried' out of 'Mechenried'). "
    "(b) left column y1846-1959 - it is the parish's own place word again "
    "(the same word class that VOIDED ctrl_20260913_220934_11 for answering "
    "q1's 'origin'), and it carries a month abbreviation to its right plus "
    "the column rule on the left edge. "
    "(c) left column y2076-2171 - the cut holds TWO STACKED lines and the "
    "upper one is clipped through its ascenders. "
    "(d) left column y2182-2262 - no padding at any width gives ink-free "
    "edges; the column rule intrudes (360 ink px on the left edge at pad 20). "
    "ALSO MEASURED, and the reason the right-hand PROSE column is not the "
    "easy answer here: its lines interleave (the step's own residual_note "
    "says so), so every prose token tested carried neighbouring ascenders or "
    "descenders on the top or bottom edge - four tokens tested at pad 16 gave "
    "top/bottom edge ink of 315/264, 120/207, 362/237 and 0/227. "
    "WHAT TO DO INSTEAD: follow step 1's proven pattern and cut the second "
    "control from a DIFFERENT FRAME in the same register series and the same "
    "scribal hand (step 1's replacement came from 03160_08_0027). A different "
    "folio cannot carry an answer to THIS entry's questions at all, which "
    "satisfies criterion (5) structurally instead of by argument. Prefer a "
    "frame with no local transcript or PAGE XML, so no machine reading of it "
    "exists anywhere and the expect can only come from ink (22.15a). "
    "NOT DONE TONIGHT ON PURPOSE: naming an expect needs the counted "
    "justification 22.15(j) requires, and with cowork-fable out of credits no "
    "card cut tonight could be spent anyway. A card stamped in a hurry is how "
    "this step lost two runs already."
)


def main():
    with open(PATH, encoding="utf-8") as fh:
        steps = json.load(fh)
    steps["2"]["controls_candidates_16sep"] = NOTE
    write_atomic(PATH, steps)
    print("recorded controls_candidates_16sep on step 2")
    print("controls still valid:",
          [c["card"] for c in steps["2"]["controls"]])


if __name__ == "__main__":
    main()
