"""RT0025 - blind runs on Henry O. Moore's 1907 New Albany death certificate.

Target ids are NEUTRAL ("h1907-f-bp", not "moore-father-ireland"): a folder name that
carries the expected answer is itself a leak. The injected commit window was checked
before dispatch and contains none of these answers - Ireland, England, Henry, Harriett,
Barnaby, James Moore, New York and Laborer are all absent from it - so unlike the
9/10 Sep runs these are blind in fact and not only in form.

Controls are four single words in the same hand from four different fields (Male,
White, Married, Laborer), each proved by eye to hold one complete word with white
margin after a first pass clipped every one of their final letters.
"""
import subprocess
import sys

IMG = "scratch/rt25/henry_o_moore_dc1907.jpg"
PY = sys.executable

C = {
    "male":    ("575,885,360,100", "Male"),
    "white":   ("1225,885,405,100", "White"),
    "married": ("1055,1315,560,95", "Married"),
    "laborer": ("955,2140,510,100", "Laborer"),
}

SCRIPT = ("a 1907 Indiana State Board of Health certificate of death, filled in by hand "
          "in American cursive over a printed form; the reverse of the sheet shows "
          "through faintly")

TARGETS = [
    ("h1907-name", "1350,650,950,100",
     "Transcribe every word written on this ruled line, exactly as it appears.",
     ("male", "white", "laborer")),
    ("h1907-dob", "880,1005,1050,95",
     "Read out every handwritten value in this row, left to right, and say which "
     "printed sub-heading each sits above.",
     ("male", "white", "married")),
    ("h1907-f-name", "880,1670,950,85",
     "Transcribe the handwritten entry on this line, word by word, exactly as written. "
     "Bracket any letter you cannot resolve.",
     ("male", "white", "laborer")),
    ("h1907-f-bp", "880,1790,950,95",
     "Transcribe the handwritten entry on this line exactly as written.",
     ("male", "white", "married")),
    ("h1907-m-maid", "875,1920,1100,100",
     "Transcribe the handwritten entry on this line, word by word, exactly as written. "
     "Bracket any letter you cannot resolve, and do not force a familiar surname onto "
     "ambiguous strokes.",
     ("male", "white", "married")),
    ("h1907-m-bp", "880,2030,950,110",
     "Transcribe the handwritten entry on this line exactly as written.",
     ("male", "white", "laborer")),
]

for tid, region, question, ctls in TARGETS:
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [PY, "tools/reading_engine.py", "ask", "--id", tid, "--image", IMG,
               "--region", region, "--scale", "2", "--pad", "0",
               "--question", question, "--script", SCRIPT, "--reader", reader]
        for c in ctls:
            reg, exp = C[c]
            cmd += ["--control", "name=%s;image=%s;region=%s;expect=%s" % (c, IMG, reg, exp)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        out = (r.stdout or "") + (r.stderr or "")
        f = [l for l in out.splitlines() if l.startswith(("PENDING", "REFUSED", "need", "unknown"))]
        print("%-14s %-14s %s" % (tid, reader, f[0] if f else out.strip()[:110]))
