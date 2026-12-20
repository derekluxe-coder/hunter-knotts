"""Bring N047 and media/383 up to date with the 2x re-read.

The first pass delivered the band at 1x (2120 px on screen) which is below this
volume's native-per-page bar, so look.py logged it under_native and the coverage
gate refused the unit -- correctly. The same region was re-rendered at 2x, the
standard N046's regions on this same film were delivered at, and both required
reader families read it again and again agreed. All four passing runs are cited.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

RUNS_1X = ["r0486_20260917_112051", "r0486_20260917_112103"]
RUNS_2X = ["r0488_20260917_113613", "r0488_20260917_113615"]

P = "record/negatives.json"
N = json.load(open(P, encoding="utf-8"))
neg = next(r for r in N if isinstance(r, dict) and r.get("negative_id") == "N047")

unit = neg["coverage"]["units"]["I185-legatee-clause"]
unit["read_by"] = RUNS_1X + RUNS_2X
unit["note"] = (
    "Controls 'mind' and 'Bank', cut from ink on this same frame and eye-confirmed at 8x, "
    "placed before the target in a blind folder of neutral filenames. FOUR passing runs, two "
    "per required reader family, all four passing both controls. "
    "TWO DELIVERIES, both recorded in record/read_log.jsonl: the first pass rendered the region "
    "at scale 1 (2120 px on screen), which is BELOW this volume's native-per-page bar of 2593 px, "
    "so look.py logged it under_native and the coverage gate refused the unit. The region was "
    "re-rendered unchanged at scale 2 (4240 px on screen) -- the standard N046's regions on this "
    "same film were delivered at -- and both families read it again. The re-ask was logged with "
    "--new-evidence stating that measured reason; it was not a re-roll for agreement, because "
    "both readers had already agreed at 1x. The engine's run ledger records the region as "
    "[2880,1360,2120,508] with padded=false on every run, so the region on this ledger is exactly "
    "the region rendered. "
    "The readers disagree about WHICH edge intrudes, so both edges are treated as carrying some "
    "intrusion; every intruding stroke belongs to this same document rather than to a "
    "neighbouring entry, so the band's contamination is internal and it is not called clean."
)
unit["shown_px"] = 4240
unit["native_per_page"] = 2593

neg["engine_answers"].update({
    RUNS_2X[0]: (
        "cowork-opus at 2x native, controls Bank+mind PASSED: 'ance of the land be rented out "
        "anually_ It is my will that my Children share my property equally &that James A, Robert "
        "HC and Ry[?]la[?] D. have One hundred Dollars extra, paid to them by my Executors, "
        "pro=vided they never touch a drop of Intoxicating Spirits, and that they all receive "
        "their share on arriving at maturity, deducting the amount charged to Sarah A Phelps, & "
        "Kitty Whitsite from their share (in a Book kept for that purpose_ I also wish my wife to "
        "hand to Mr Whitsite my'. At 2x this reader reads the second son's middle initials as 'HC' "
        "where at 1x it read 'H.', and marks the third given name Ry[?]la[?] -- MORE doubt on that "
        "name at higher resolution, not less, which is recorded rather than smoothed."
    ),
    RUNS_2X[1]: (
        "cowork-fable at 2x native, controls Bank+mind PASSED: 'ance of the land be rented out "
        "anually_ It is my will that my children share my property equally & that James A, Robert "
        "H and Rylan[?] D. have one hundred Dollars extra, paid to them by my Executors, pro= "
        "vided they never touch a drop of Intoxicating Spirits, and that they all receive their "
        "share on arriving at maturity, deducting-the amount charged to Sarah A Phelps, & Kitty "
        "Whitsite[?] from their share (in a Book kept for that purpose_ I also wish my wife to "
        "hand to Mr Whitsite[?] my'. This reader's stated confidence rose from medium at 1x to "
        "HIGH at 2x, which is consistent with the resolution correction being real."
    ),
})

neg["what_was_found"] = neg["what_was_found"].replace(
    "Both required reader families, blind and independently, name the same six persons and no "
    "others:",
    "Both required reader families, blind and independently, and then BOTH AGAIN on a 2x "
    "re-render, name the same six persons and no others:"
)

write_atomic(P, N)
print("N047 updated: 4 runs cited")

# --- the source's own record of what certified it -------------------------
PS = "record/sources.json"
S = json.load(open(PS, encoding="utf-8"))
NAME = "media/383_1855_will_Jessamine_KY_Will_Book_I_p185_legatee_clause.jpg"
src = next(s for s in S if isinstance(s, dict) and s.get("image") == NAME)
src["verified_against_image"] = (
    "Blind controlled reads by both required reader families, 17 Sep 2026, FOUR passing runs: "
    "r0486_20260917_112051 (cowork-opus, 1x) and r0486_20260917_112103 (cowork-fable, 1x), then "
    "r0488_20260917_113613 (cowork-opus, 2x) and r0488_20260917_113615 (cowork-fable, 2x). All "
    "four passed controls 'Bank' and 'mind'. The 2x pass exists because the 1x delivery (2120 px "
    "on screen) fell below this volume's native-per-page bar of 2593 px and look.py logged it "
    "under_native; the re-ask carried --new-evidence naming that measured reason. Both deliveries "
    "are in record/read_log.jsonl. Control cards were cut from ink on this same frame and "
    "eye-confirmed at 8x; both lie far outside the target band and neither word occurs inside it."
)
src["caption"] = src["caption"].replace(
    "Engine runs r0486_20260917_112051 (cowork-opus) and r0486_20260917_112103 "
    "(cowork-fable). ",
    "Engine runs r0486_20260917_112051 / r0488_20260917_113613 (cowork-opus, at 1x then 2x) and "
    "r0486_20260917_112103 / r0488_20260917_113615 (cowork-fable, at 1x then 2x) -- four passing "
    "runs, all four passing both controls, all four agreeing on the name list. "
)
write_atomic(PS, S)
print("media/383 source updated")
