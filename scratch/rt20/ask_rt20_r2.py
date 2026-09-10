# ask_rt20_r2.py - ROUND 2 of the RT0020 blind reads.
#
# WHY A ROUND 2: every round-1 crop was cut from coordinates eyeballed off a downscaled
# overview, and clipped the right-hand end of each line and the money columns. Six of the
# fourteen readers reported the truncation independently and unprompted ("the crop is cut
# at the right margin"; "the cents digits run past the right edge"), and the two facts the
# route actually turns on were among the casualties: the final digit of the first
# settlement's year, and the administrator's surname in the H 575 heading.
# Round 2's regions come from a measured column ink profile of each page half
# (scratch/rt20/extent.py), out to the full written width:
#     frame 330 right page  text 2374..4731      frame 331 left page  text  561..2517
#     frame 492 right page  text 2623..5212      frame 493 left page  text  696..2654
#
# CONTROLS are the same hand-padded, visually proven single words, with --pad 0 so the
# engine's 35%-of-short-side growth cannot drag a neighbouring line into them. For the
# I 238 target the Kentucky control is taken from frame 331 instead of 493, because the
# 493 crop sits inside the widened target block.
import subprocess, sys, os

PY = sys.executable
ROOT = r"C:\Users\derek\hunter-knotts"
IMG = lambda n: "scratch/jess_pr_HI_img%03d.jpg" % n

C_DEBITS = "name=c1;image=%s;region=3395,410,340,145;expect=Debits;scale=3" % IMG(330)
C_CREDITS = "name=c2;image=%s;region=3215,1580,375,140;expect=Credits;scale=3" % IMG(330)
C_KY_493 = "name=c3;image=%s;region=930,712,270,115;expect=Kentucky;scale=3" % IMG(493)
C_KY_331 = "name=c3;image=%s;region=890,955,360,125;expect=Kentucky;scale=3" % IMG(331)

SCRIPT = "an 1850s Kentucky county court will-book page in American cursive"

NEW_EV = ("round 1's crop of this target was cut from eyeballed overview coordinates and "
          "clipped the right-hand end of every line and the money column; six readers "
          "reported the truncation independently and unprompted, and the two facts this "
          "route turns on (the year's final digit and the administrator's surname) fell "
          "outside the crop. The region is re-cut from a measured column ink profile of "
          "the page half, out to the full written width. Same page, same hand, same "
          "controls; strictly more of the same text is now visible.")

TARGETS = [
    # id, frame, region, controls, question
    ("nh1854-h575-heading", 330, "2370,120,2361,290", [C_DEBITS, C_CREDITS, C_KY_493],
     "Transcribe every word of this entry heading exactly as written, line by line. Give "
     "the date line first, including all four digits of the year. Put any word you cannot "
     "resolve in square brackets."),

    ("nh1854-h575-hunter-debits", 330, "2600,880,2131,660", [C_DEBITS, C_CREDITS, C_KY_493],
     "Transcribe each line of this list exactly as written, one line per output line, "
     "including every surname, every ditto mark and the figures in the ruled money columns "
     "at the right. Put any word you cannot resolve in square brackets."),

    ("nh1854-h576-balance", 331, "520,630,2010,300", [C_DEBITS, C_CREDITS, C_KY_493],
     "Transcribe every word and every figure in this block exactly as written, line by "
     "line, including the whole of each figure in the ruled money column at the right, "
     "dollars and cents. Put anything you cannot resolve in square brackets."),

    ("nh1854-h576-certificate", 331, "500,930,2030,590", [C_DEBITS, C_CREDITS, C_KY_493],
     "Transcribe this court certificate word for word, line by line, including every "
     "personal name, the month, and all four digits of the year. Put any word you cannot "
     "resolve in square brackets."),

    ("nh1855-i237-heading", 492, "2900,830,2312,290", [C_DEBITS, C_CREDITS, C_KY_493],
     "Transcribe every word of this entry heading exactly as written, line by line, "
     "including the date. Put any word you cannot resolve in square brackets."),

    ("nh1855-i237-distribution", 492, "2900,2250,2312,1010", [C_DEBITS, C_CREDITS, C_KY_493],
     "Transcribe every line of this block exactly as written, one line per output line, "
     "including any leading words that are not names, every personal name in the order "
     "written, the voucher numbers and the figures in the ruled money columns at the right. "
     "Put any letter you cannot resolve in square brackets."),

    ("nh1855-i238-certificate", 493, "620,700,2080,610", [C_DEBITS, C_CREDITS, C_KY_331],
     "Transcribe this block word for word, line by line, including every personal name, "
     "the month, and all four digits of the year. Put any word you cannot resolve in "
     "square brackets."),
]

READERS = ["cowork-opus", "cowork-fable"]

os.chdir(ROOT)
made = []
for tid, frame, region, controls, question in TARGETS:
    for reader in READERS:
        cmd = [PY, "tools/reading_engine.py", "ask",
               "--id", tid, "--image", IMG(frame), "--region", region,
               "--scale", "2", "--pad", "0", "--script", SCRIPT,
               "--question", question, "--reader", reader,
               "--new-evidence", NEW_EV]
        for c in controls:
            cmd += ["--control", c]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (r.stdout or "") + (r.stderr or "")
        got = None
        for line in out.splitlines():
            for tok in line.split():
                if tok.startswith(tid + "__"):
                    got = tok
        if got:
            made.append(got)
            print("built  %s" % got)
        else:
            print("FAILED %s %s rc=%d\n%s" % (tid, reader, r.returncode, out.strip()[:600]))

with open("scratch/rt20/runs_r2.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(made) + "\n")
print("\n%d round-2 runs built" % len(made))
