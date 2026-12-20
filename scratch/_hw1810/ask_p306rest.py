"""Certify the lower half of page 306: executor clause, date, signature, probate.

The control word is cut from page 304, a DIFFERENT image, because the earlier
control ('Roberts') sits inside these target bands - a control inside the target
would be handed to the reader twice and prove nothing.
"""
import subprocess
import sys

P304 = "snap/main/media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P306 = ("snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
        "_p306_heirs_signature_probate.jpg")

CONTROL = f"name=w1;image={P304};region=1375,2335,330,125;expect=Kentucky;scale=5"

QUESTION = ("Transcribe this passage exactly as written, word for word, keeping the "
            "original spelling. Note any place where a signature is made with a mark "
            "rather than written out. Then, separately, list every personal name that "
            "appears, and for each say what role the passage gives that person.")
SCRIPT = "an 1810 county will book page in American English clerk's cursive"

TARGETS = [
    ("hh1810-p306-executor", "290,1380,1810,800"),
    ("hh1810-p306-signature-probate", "290,2140,1810,1250"),
]

pending = []
for tid, region in TARGETS:
    for reader in ("cowork-opus", "cowork-fable"):
        cmd = [sys.executable, "tools/reading_engine.py", "ask",
               "--id", tid, "--image", P306, "--region", region,
               "--scale", "2", "--question", QUESTION, "--script", SCRIPT,
               "--control", CONTROL, "--reader", reader]
        r = subprocess.run(cmd, capture_output=True, text=True)
        run_id = None
        for line in r.stdout.splitlines():
            if line.startswith("PENDING "):
                run_id = line.split()[1]
        print(f"{tid:32s} {reader:14s} -> {run_id or r.stdout.strip()[-200:]}")
        if run_id:
            pending.append(run_id)

open("scratch/_hw1810/pending_p306.txt", "w").write(" ".join(pending))
print("\n" + " ".join(pending))
