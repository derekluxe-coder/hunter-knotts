"""The kn1900 re-ask, owed since 6 Sep and not attempted on 7, 8 or 9 Sep.

media/351, the 1900 Monroe Township sheet, household of JOSEPH KNOTT(S) (ahn 48).
The third person in the house is entered as "Pearl W" under a ditto rule for the
surname, and Ancestry's index calls that person the head's MOTHER - which, if the
schedule says so, names ahn 97. The record has never accepted it: the orchestrator
read the cell differently, and on 6 Sep four blind runs were VOID BY CONSTRUCTION
because their controls were cut one row-pitch high with no padding.

WHAT IS DIFFERENT NOW: the engine pads every crop (7/8 Sep fix), the controls here are
three single words cut by hand from the SAME SHEET and proved by eye, and the target
ids are NEUTRAL - "m351-c3-rel", not "kn1900-mother" - because a folder name that
carries the expected answer is itself a leak (9 Sep lesson).

CONTROL CHOICE, and rule 26a: Head, Wife and Farmer are all on this sheet in this
hand and NONE of them can be the answer to the relation cell of a female third person
in the household. "Daughter" and "Son" are on the sheet too and are deliberately NOT
used: Daughter is a live candidate answer.
"""
import subprocess
import sys

IMG = "snap/main/media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
PY = sys.executable

CONTROLS = {
    "head":   ("898,1872,142,63", "Head"),
    "wife":   ("898,1926,194,64", "Wife"),
    "farmer": ("2600,1865,450,75", "Farmer"),
}

SCRIPT = ("one line of a 1900 U.S. federal census population schedule, in the "
          "enumerator's cursive over a printed ruled form. THE INK ON THIS SHEET IS "
          "VERY PALE and the printed rules are darker than the writing; say so if a "
          "stroke will not resolve rather than choosing the likeliest word")

TARGETS = [
    ("m351-c3-rel", "900,1978,260,68",
     "This is one cell of the RELATION column, whose printed heading is 'Relationship "
     "of each person to the head of the family'. Transcribe what is written in it. If "
     "the cell is blank, say blank. If strokes are present but will not resolve, say "
     "so and give the alternatives you can and cannot exclude."),
    ("m351-c3-name", "420,1975,490,73",
     "This is one cell of the NAME column. Transcribe everything written in it, and "
     "say whether the surname is written out or carried by a ditto rule."),
]

for tid, region, question in TARGETS:
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [PY, "tools/reading_engine.py", "ask", "--id", tid, "--image", IMG,
               "--region", region, "--scale", "4", "--pad", "0",
               "--question", question, "--script", SCRIPT, "--reader", reader]
        for c in CONTROLS:
            reg, exp = CONTROLS[c]
            cmd += ["--control", "name=%s;image=%s;region=%s;expect=%s;scale=4"
                    % (c, IMG, reg, exp)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        out = (r.stdout or "") + (r.stderr or "")
        first = [l for l in out.splitlines() if l.startswith(("PENDING", "REFUSED", "need", "unknown"))]
        print("%-14s %-14s %s" % (tid, reader, first[0] if first else out.strip()[:110]))
