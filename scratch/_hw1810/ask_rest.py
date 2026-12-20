"""Blind runs for the remaining will bands, both required families.

The control word is cut from a DIFFERENT page than any target here, so it cannot
sit inside the band the reader is asked to transcribe.
"""
import subprocess
import sys

P304 = "snap/main/media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P305 = "snap/main/media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"
P306 = ("snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
        "_p306_heirs_signature_probate.jpg")

CONTROL = f"name=w1;image={P306};region=645,2345,320,115;expect=Roberts;scale=5"

QUESTION = ("Transcribe this passage exactly as written, word for word, keeping the "
            "original spelling and punctuation. Where a line runs off the edge of the "
            "leaf and a letter is cut, mark it. Then, separately, list every personal "
            "name that appears in the passage.")
SCRIPT = "an 1810 Kentucky county will book page in American English clerk's cursive"

TARGETS = [
    ("hh1810-p304-will-opening", P304, "300,2200,1780,1190"),
    ("hh1810-p305-upper",        P305, "120,150,1940,1640"),
    ("hh1810-p305-lower",        P305, "120,1740,1940,1660"),
]

pending = []
for tid, img, region in TARGETS:
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [sys.executable, "tools/reading_engine.py", "ask",
               "--id", tid, "--image", img, "--region", region,
               "--scale", "2", "--question", QUESTION, "--script", SCRIPT,
               "--control", CONTROL, "--reader", reader]
        r = subprocess.run(cmd, capture_output=True, text=True)
        out = r.stdout.strip()
        run_id = None
        for line in out.splitlines():
            if line.startswith("PENDING "):
                run_id = line.split()[1]
        print(f"{tid:28s} {reader:14s} -> {run_id or out[-200:]}")
        if run_id:
            pending.append(run_id)

print("\nPENDING RUNS:")
print(" ".join(pending))
open("scratch/_hw1810/pending_rest.txt", "w").write(" ".join(pending))
