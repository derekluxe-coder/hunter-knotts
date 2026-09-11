"""Build the RT0028 blind runs: 4 targets x cowork-opus + cowork-fable.

Every crop below was placed from an INK PROFILE in native coordinates (never from a
scaled overview) and then PROVED BY EYE at dispatch scale -- scratch/n11/
proof_controls.jpg was the first attempt and every one of its three boxes was wrong,
which is why the boxes here come from scratch/n11/wordsheet.py, whose tile labels ARE
the region strings.  --pad 0 because the boxes already carry their own clearance.

LEAK CHECK, DECLARED (section 19 rule ii, run before dispatch):
  git log -5 --format='%s%n%b' grepped token by token.  ZERO hits for Giboney,
  Goboney, Nancy, Hannah, sister, forty, acre, undivided, 1857, reside, Portwood,
  Daniel, Marion.  NEAR MISSES, declared rather than ignored: 'third' x3 ("a third
  country", "a third"), 'seven' x1 ("the seven blind-read regions") - unrelated
  contexts, no fraction and no acreage.  'Mary' x1 ("Mary J. was a Kilgore wife")
  and 'Jessamine' x1 ("Jessamine DEED books") ARE in the window, so the target that
  would have asked for the testatrix's own given name and county IS NOT ASKED THIS
  SESSION and is owed a clean re-ask.
TARGET IDS ARE NEUTRAL (section 21 rule): 'p469' is the page number and is the
answer to nothing.
"""
import subprocess
import sys

IMG = "scratch/n11/mary_hunter_will_1857.jpg"
SCRIPT = ("a mid-19th-century Kentucky county will book, English copperplate cursive "
          "in iron-gall ink, recorded by a court clerk")

CONTROLS = [
    "name=c1;image=%s;region=3858,2460,152,120;expect=Clerk" % IMG,
    "name=c2;image=%s;region=3362,2460,212,120;expect=Melvin" % IMG,
    "name=c3;image=%s;region=4451,2460,174,120;expect=Court" % IMG,
]

TARGETS = [
    ("p469-tA", "2975,1535,2045,180", "3",
     "The TARGET crop holds two consecutive hand-written lines from the body of a "
     "recorded document. Transcribe every word of both lines exactly as written, "
     "including any word broken by a hyphen at the end of the first line. Then, "
     "separately: spell out letter by letter each of the two personal names that "
     "appear, and state which letters you are certain of and which you are not. "
     "Do not supply any word that is not on the paper."),
    ("p469-tB", "3391,1574,195,130", "6",
     "The TARGET crop shows one hand-written word. Spell it out letter by letter, "
     "describing the stroke evidence for each letter, and say which letters you "
     "cannot resolve. Do not guess a familiar word from its overall shape."),
    ("p469-tD", "2975,1640,2045,130", "3",
     "The TARGET crop holds one hand-written line. Transcribe it exactly. Then state "
     "separately every quantity written in it, in the words the paper uses."),
    ("p469-tF", "2975,1955,2045,180", "3",
     "The TARGET crop holds two consecutive hand-written lines. Transcribe every "
     "word and every figure exactly as written. Do not supply anything that is not "
     "on the paper, and say which figures you cannot resolve."),
]

READERS = ["cowork-opus", "cowork-fable"]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for tid, region, scale, q in TARGETS:
        if only and only not in tid:
            continue
        for reader in READERS:
            cmd = [sys.executable, "tools/reading_engine.py", "ask",
                   "--id", tid, "--image", IMG, "--region", region,
                   "--scale", scale, "--pad", "0",
                   "--question", q, "--script", SCRIPT, "--reader", reader]
            for c in CONTROLS:
                cmd += ["--control", c]
            print("\n=== %s / %s" % (tid, reader))
            r = subprocess.run(cmd, capture_output=True, text=True)
            print((r.stdout or "").strip() or (r.stderr or "").strip()[:800])


if __name__ == "__main__":
    main()
