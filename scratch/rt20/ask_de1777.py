# ask_de1777.py - blind certification of the 6 Feb 1777 baptism entry, Humprechtshausen
# (register 216 folio 97), route RT0032.
#
# CONTROLS: the prep lane's manufactured candidates FAILED eye-confirmation (step 0 of the
# certification order did its job): ctrl_..._00 "parocho" is a three-line crop whose first
# word is a different word entirely, and ctrl_..._01 "Levante" is clipped on both sides.
# Both would be VOID by the single-word rule. These two are hand-cut from the SAME opening,
# widened until the whole word sits inside the box with white margin, and proved by eye:
#   c1 "Nagel"  frame 216_folio97_1777  211,1784,221,105   (left leaf margin, isolated)
#   c2 "Ibidem" frame 216_folio97_1777  301,1242,177,68    (left leaf, line start, isolated)
# Both are OFF-TARGET (left leaf; the entry is on the right leaf, x>=1567). --pad 0 because
# the boxes are already padded by hand; the engine's 35% growth would pull neighbouring
# lines into both.
# The question names neither control word and pre-states nothing (rule 26a).
import subprocess, sys, os

PY = sys.executable
ROOT = r"C:\Users\derek\hunter-knotts"
IMG = "scratch/matricula/216_folio97_1777.jpg"

CONTROLS = [
    "name=c1;image=%s;region=211,1784,221,105;expect=Nagel;scale=4" % IMG,
    "name=c2;image=%s;region=301,1242,177,68;expect=Ibidem;scale=4" % IMG,
]

SCRIPT = ("an 18th-century Catholic parish register from Franconia, written in Latin in a "
          "German-influenced cursive hand")

QUESTION = (
    "This band holds one complete baptism entry of five lines, dated the sixth of February, "
    "with the tail of the previous entry above it and the first line of the next below. "
    "Transcribe THAT five-line entry only, word for word, line by line, exactly as written. "
    "Give the child's name, then the father's name, then the mother's given name AND the "
    "maiden surname written after her given name, then the godparent line. Put any word or "
    "letter you cannot resolve in square brackets, and do not complete a name whose letters "
    "you cannot see.")

TARGET = "1567,1010,1448,330"

os.chdir(ROOT)
made = []
for reader in ("cowork-opus", "cowork-fable"):
    cmd = [PY, "tools/reading_engine.py", "ask",
           "--id", "de1777-baptism-parents",
           "--image", IMG, "--region", TARGET,
           "--scale", "2", "--pad", "0",
           "--script", SCRIPT, "--question", QUESTION,
           "--reader", reader]
    for c in CONTROLS:
        cmd += ["--control", c]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    got = None
    for line in out.splitlines():
        for tok in line.split():
            if tok.startswith("de1777-baptism-parents__"):
                got = tok
    if got:
        made.append(got); print("built", got)
    else:
        print("FAILED", reader, "rc=%d" % r.returncode); print(out.strip()[:700])

with open("scratch/rt20/runs_de.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(made) + "\n")
print("\n%d runs built" % len(made))
