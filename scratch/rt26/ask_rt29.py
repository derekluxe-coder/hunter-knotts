"""Build the RT0029 blind runs: 4 targets x cowork-opus + cowork-fable.

Every crop below was proved by eye BEFORE dispatch (three rounds of it -- rounds 1
and 2 were clipped or multi-word), and every control x-extent comes from a column
ink profile, not from an overview. Run with --pad 0 because the boxes are already
correctly padded and the engine's default 35%-of-short-side growth would drag the
neighbouring line back in (the other half of engineering debt 19).

CONTEXT LEAK, DECLARED: commit f358fef carries "Joseph Knotts was in Rush County
before ...", so the GROOM's name and the county are in every subagent's injected
start-up context. No target below asks for the groom's name. The bride's surname,
the dates and the officiant are absent from the whole five-commit window (checked
token by token).
"""
import subprocess
import sys

IMG = "scratch/rt26/rush_marriage_1871.jpg"
SCRIPT = "a 19th-century Indiana county register, English copperplate cursive in iron-gall ink"

CONTROLS = [
    "name=c1;image=%s;region=3066,2652,179,68;expect=empowered" % IMG,
    "name=c2;image=%s;region=3919,2652,178,68;expect=authorized" % IMG,
    "name=c3;image=%s;region=3165,3424,152,66;expect=marriage" % IMG,
]

TARGETS = [
    ("m1871-index-second-name", "2540,2404,570,104",
     "The TARGET crop is a hand-written line from the margin index of a county "
     "register. Transcribe the words in it exactly as written. Then spell the LAST "
     "word out letter by letter, and say which letters you are sure of and which you "
     "are not."),
    ("m1871-return-second-name", "2565,3492,615,112",
     "The TARGET crop is part of a hand-completed line in a printed county register. "
     "Transcribe every hand-written word in the crop exactly as written. Then spell "
     "the LAST word out letter by letter, saying which letters are certain."),
    ("m1871-return-date", "3270,3496,1150,88",
     "The TARGET crop is part of a hand-completed line in a printed county register. "
     "Transcribe the day figure, the month name and the year figures exactly as they "
     "are written on the paper. Do not supply anything that is not written."),
    ("m1871-officiant", "3680,3594,590,100",
     "The TARGET crop shows a signature written at the foot of an entry in a county "
     "register. Transcribe it exactly, letter by letter where you can, and say which "
     "parts you cannot resolve."),
]

READERS = ["cowork-opus", "cowork-fable"]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for tid, region, q in TARGETS:
        if only and only not in tid:
            continue
        for reader in READERS:
            cmd = [sys.executable, "tools/reading_engine.py", "ask",
                   "--id", tid, "--image", IMG, "--region", region,
                   "--scale", "3", "--pad", "0",
                   "--question", q, "--script", SCRIPT, "--reader", reader]
            for c in CONTROLS:
                cmd += ["--control", c]
            print("\n=== %s / %s" % (tid, reader))
            r = subprocess.run(cmd, capture_output=True, text=True)
            print(r.stdout.strip() or r.stderr.strip()[:600])


if __name__ == "__main__":
    main()
