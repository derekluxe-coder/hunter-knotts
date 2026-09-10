"""RT0021 - build the blind folders for media 376 (Elmer La Fayette Kilgore's
1937 Indiana death certificate).

Every region below is NATIVE and was placed from the form's own horizontal
rules and the dark-ink word extents, then PROVED BY EYE at magnification
(out/_tmp/rt21_c3.jpg, rt21_t2a.jpg, rt21_t3.jpg) before any reader saw it.
Controls are four isolated single words in the same hand, each holding one
complete word with white margin, so --pad 0 is correct (RT0020's lesson: the
engine's 35%-of-short-side growth drags the neighbouring line into a crop that
is already correctly padded).

The AGE target does not use the 'Farmer' control: the two boxes overlap by
16 px of the F's ascender, and a control must not appear inside its own target.
"""
import subprocess
import sys

IMG = "scratch/rt21/elmer_dc1937.jpg"
PY = sys.executable

CONTROLS = {
    "male":    ("398,856,250,78", "Male"),
    "white":   ("700,856,260,78", "White"),
    "married": ("994,872,390,76", "Married"),
    "farmer":  ("915,1174,430,98", "Farmer"),
}

SCRIPT = ("a 1937 Indiana State Board of Health death certificate, filled in "
          "by hand in American cursive over a printed form; the reverse of the "
          "form shows through the paper as faint ghost text")

TARGETS = [
    ("rt21-fullname",      "620,604,1360,102",
     "Transcribe every word written on the ruled line, exactly as it appears. "
     "If a letter is uncertain give the alternatives in square brackets.",
     ("male", "white", "farmer")),
    ("rt21-father-name",   "580,1488,840,96",
     "Transcribe the handwritten entry on this line, word by word, exactly as "
     "written. Bracket any letter you cannot resolve.",
     ("male", "white", "farmer")),
    ("rt21-mother-maiden", "640,1626,780,90",
     "Transcribe the handwritten entry on this line, word by word, exactly as "
     "written. Bracket any letter you cannot resolve.",
     ("male", "white", "farmer")),
    ("rt21-birthplace",    "660,1420,780,84",
     "Transcribe the handwritten entry on this line exactly as written, "
     "including any punctuation and any abbreviation.",
     ("male", "married", "farmer")),
    ("rt21-informant",     "595,1776,905,96",
     "Transcribe the handwritten entry on this line, word by word, exactly as "
     "written. Bracket any letter you cannot resolve.",
     ("male", "white", "farmer")),
    ("rt21-spouse",        "600,950,805,112",
     "Transcribe the handwritten entry on this line, word by word, exactly as "
     "written. Bracket any letter you cannot resolve.",
     ("male", "white", "farmer")),
    ("rt21-deathdate",     "1490,828,1015,124",
     "Read out every handwritten value in this row, left to right, and say "
     "which printed box each one sits above.",
     ("male", "white", "married")),
    ("rt21-age",           "376,1085,1044,105",
     "Read out every handwritten figure in this row, left to right, and say "
     "which printed column heading each figure sits under. If a figure is "
     "ambiguous give the alternatives.",
     ("male", "white", "married")),
    ("rt21-burial",        "335,1898,1165,94",
     "Transcribe every handwritten word and figure on this line, left to "
     "right, exactly as written.",
     ("male", "white", "farmer")),
]

READERS = ("cowork-opus", "cowork-fable")

for tid, region, question, ctls in TARGETS:
    for reader in READERS:
        cmd = [PY, "tools/reading_engine.py", "ask",
               "--id", tid, "--image", IMG, "--region", region,
               "--scale", "2", "--pad", "0",
               "--question", question, "--script", SCRIPT,
               "--reader", reader]
        for c in ctls:
            reg, exp = CONTROLS[c]
            cmd += ["--control", "name=%s;image=%s;region=%s;expect=%s" % (c, IMG, reg, exp)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        out = (r.stdout or "") + (r.stderr or "")
        first = [l for l in out.splitlines() if l.startswith(("PENDING", "REFUSED", "need ", "unknown"))]
        print("%-20s %-14s %s" % (tid, reader, first[0] if first else out.strip()[:120]))
