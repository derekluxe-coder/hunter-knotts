"""Build blind engine runs for BOTH required reader families on the decisive clause.

The control is a SINGLE word ('Roberts', from the witness list further down the
same page, same hand, same ink) - the 18 Sep lesson was that a multi-word control
carried with a one-word expectation voids the run through no fault of the reader.
The question deliberately does not name any person, a count, or the control word.
"""
import subprocess
import sys

IMG = ("snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A"
       "_p306_heirs_signature_probate.jpg")

QUESTION = ("Transcribe this passage exactly as written, word for word, keeping the "
            "original spelling and punctuation. Then, separately, list every personal "
            "name that appears in the passage.")
SCRIPT = "an 1810 Kentucky county will book page in American English clerk's cursive"

CONTROL = f"name=w1;image={IMG};region=645,2345,320,115;expect=Roberts;scale=5"

for reader in ("cowork-opus", "cowork-fable"):
    cmd = [sys.executable, "tools/reading_engine.py", "ask",
           "--id", "hh1810-p306-firstwife-children",
           "--image", IMG,
           "--region", "300,370,1800,640",
           "--scale", "2",
           "--question", QUESTION,
           "--script", SCRIPT,
           "--control", CONTROL,
           "--reader", reader]
    print("=" * 70)
    print("READER:", reader)
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(r.stdout.strip()[-1500:])
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip()[-600:])
