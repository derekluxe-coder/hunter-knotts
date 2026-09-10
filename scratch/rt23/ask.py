"""RT0023 - blind runs on the 1900 Pipe Creek sheet (media 377-to-be).

Regions placed from the schedule's own row rules; controls are three single
relation/occupation words in the same enumerator's hand, each proved by eye to
hold one complete word with white margin, so --pad 0 is correct.
"Son" is NOT used as a control: two of the four targets answer "Step-son".
"""
import subprocess
import sys

IMG = "scratch/rt23/cen1900_pipecreek_leer.jpg"
PY = sys.executable

CONTROLS = {
    "father":   ("915,2074,183,48", "Father"),
    "daughter": ("915,928,190,56", "Daughter"),
    "baker":    ("2620,1288,280,58", "Baker"),
}

SCRIPT = ("one line of a 1900 U.S. federal census population schedule, "
          "written in the enumerator's cursive over a printed ruled form; "
          "the columns crossed are, left to right, NAME (surname then given "
          "name, a ditto rule where the surname repeats), RELATION to the head "
          "of the family, colour, sex, month of birth, year of birth, age at "
          "last birthday, and marital condition")

QUESTION = ("Transcribe every handwritten value on this line, left to right, "
            "and say which column each one sits in. Bracket anything you "
            "cannot resolve; say if the surname is a ditto rule rather than a "
            "written word.")

TARGETS = [
    ("rt23-line67-head",   "440,1763,1140,57"),
    ("rt23-line68-wife",   "440,1816,1140,56"),
    ("rt23-line71-joseph", "440,1966,1140,56"),
    ("rt23-line72-elmer",  "440,2018,1140,55"),
]

for tid, region in TARGETS:
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [PY, "tools/reading_engine.py", "ask",
               "--id", tid, "--image", IMG, "--region", region,
               "--scale", "2", "--pad", "0",
               "--question", QUESTION, "--script", SCRIPT, "--reader", reader]
        for c in CONTROLS:
            reg, exp = CONTROLS[c]
            cmd += ["--control", "name=%s;image=%s;region=%s;expect=%s" % (c, IMG, reg, exp)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        out = (r.stdout or "") + (r.stderr or "")
        first = [l for l in out.splitlines() if l.startswith(("PENDING", "REFUSED", "need", "unknown"))]
        print("%-22s %-14s %s" % (tid, reader, first[0] if first else out.strip()[:110]))
