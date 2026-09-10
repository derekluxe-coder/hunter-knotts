# ask_rt20.py - build the blind reading runs for RT0020 (Nathan Hunter's estate,
# Jessamine Co. Ky. Will Book H 575-576 and I 237-238).
#
# CONTROLS: three isolated single words, each crop cut BY HAND and proved by eye to
# hold one complete word with white margin on all four sides (scratch/rt20/v2_*.jpg,
# v3_ky_a.jpg).  Because they are already padded, the run uses --pad 0: the engine's
# default 35%-of-short-side growth would drag the neighbouring line into every one of
# them (that is what voided the 6 Sep runs from the other direction).
#   c1  "Debits"    frame 330  3395,410,340,145
#   c2  "Credits"   frame 330  3215,1580,375,140
#   c3  "Kentucky"  frame 493   930,712,270,115
# No question below uses any of those three words (rule 26a).
import subprocess, sys, os

PY = sys.executable
ROOT = r"C:\Users\derek\hunter-knotts"
IMG = lambda n: "scratch/jess_pr_HI_img%03d.jpg" % n

CONTROLS = [
    "name=c1;image=%s;region=3395,410,340,145;expect=Debits;scale=3" % IMG(330),
    "name=c2;image=%s;region=3215,1580,375,140;expect=Credits;scale=3" % IMG(330),
    "name=c3;image=%s;region=930,712,270,115;expect=Kentucky;scale=3" % IMG(493),
]

SCRIPT = "an 1850s Kentucky county court will-book page in American cursive"

TARGETS = [
    ("nh1854-h575-heading", 330, "2400,140,1900,270",
     "Transcribe every word of this entry heading exactly as written, line by line. "
     "Give the date line first. Put any word you cannot resolve in square brackets."),
    ("nh1854-h575-hunter-debits", 330, "2500,900,1600,610",
     "Transcribe each line of this list exactly as written, one line per output line, "
     "including every surname and every ditto mark. Put any word you cannot resolve in "
     "square brackets."),
    ("nh1854-h576-balance", 331, "330,660,2050,250",
     "Transcribe every word and every figure in this block exactly as written, line by line."),
    ("nh1854-h576-certificate", 331, "320,950,2100,560",
     "Transcribe this court certificate word for word, line by line, including every personal "
     "name and the month and year. Put any word you cannot resolve in square brackets."),
    ("nh1855-i237-heading", 492, "2660,840,2250,260",
     "Transcribe every word of this entry heading exactly as written, line by line, including "
     "the date. Put any word you cannot resolve in square brackets."),
    ("nh1855-i237-distribution", 492, "2660,2290,1560,930",
     "List every personal name that appears in this column, in the order written, one name per "
     "output line, exactly as written. If a line begins with words that are not part of a name, "
     "transcribe those words too. Put any letter you cannot resolve in square brackets."),
    ("nh1855-i238-certificate", 493, "320,835,2100,440",
     "Transcribe this court certificate word for word, line by line, including every personal "
     "name and the month and year. Put any word you cannot resolve in square brackets."),
]

READERS = ["cowork-opus", "cowork-fable"]

os.chdir(ROOT)
made = []
for tid, frame, region, question in TARGETS:
    for reader in READERS:
        cmd = [PY, "tools/reading_engine.py", "ask",
               "--id", tid,
               "--image", IMG(frame),
               "--region", region,
               "--scale", "2",
               "--pad", "0",
               "--script", SCRIPT,
               "--question", question,
               "--reader", reader]
        for c in CONTROLS:
            cmd += ["--control", c]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (r.stdout or "") + (r.stderr or "")
        print("=" * 70)
        print(tid, reader, "rc=%d" % r.returncode)
        print(out.strip()[:1200])
        for line in out.splitlines():
            if "__" in line and (tid in line):
                for tok in line.split():
                    if tok.startswith(tid + "__"):
                        made.append(tok)
print("\n=== RUNS BUILT ===")
for m in made:
    print(m)
open("scratch/rt20/runs.txt", "w", encoding="utf-8").write("\n".join(made) + "\n")
