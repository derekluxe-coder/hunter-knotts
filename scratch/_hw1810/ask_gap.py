"""Close the one uncovered strip of page 306 so the coverage ledger can tile the will.

The children band was declared y370-1010 and the executor band y1380-2180, which
leaves the page's first lines and the strip between them outside any DECLARED
roi. Both strips fell inside other runs' padding and were in fact transcribed,
but padding is not a declaration - a negative's coverage has to be enumerated,
so the strip gets its own controlled two-family read.
"""
import subprocess
import sys

P304 = "snap/main/media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P306 = ("snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
        "_p306_heirs_signature_probate.jpg")

CONTROL = f"name=w1;image={P304};region=1375,2335,330,125;expect=Kentucky;scale=5"
QUESTION = ("Transcribe this passage exactly as written, word for word, keeping the "
            "original spelling. Then, separately, list every personal name that "
            "appears in the passage.")
SCRIPT = "an 1810 county will book page in American English clerk's cursive"

pending = []
for reader in ("cowork-opus", "cowork-fable"):
    cmd = [sys.executable, "tools/reading_engine.py", "ask",
           "--id", "hh1810-p306-top-strip", "--image", P306,
           "--region", "290,180,1810,1270", "--scale", "2",
           "--question", QUESTION, "--script", SCRIPT,
           "--control", CONTROL, "--reader", reader]
    r = subprocess.run(cmd, capture_output=True, text=True)
    run_id = None
    for line in r.stdout.splitlines():
        if line.startswith("PENDING "):
            run_id = line.split()[1]
    print(f"{reader:14s} -> {run_id or r.stdout.strip()[-200:]}")
    if run_id:
        pending.append(run_id)

open("scratch/_hw1810/pending_gap.txt", "w").write(" ".join(pending))
