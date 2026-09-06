# -*- coding: utf-8 -*-
"""6 Sep 2026 (morning session, lane C): strong controlled reads of the two Fairview register pages that hold the Moore burials of
1866-1880 (images 356 and 357, printed typescript), for the negative N043 (no James W. Moore). Reader claude-opus (a strong reader
under policy.negatives); controls are same-page printed lines pre-scaled x2; the question names no control word."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
N3 = os.path.join(WS, "scratch", "n3")
MED = os.path.join(WS, "snap", "main", "media")
def ctl(name, fname, expect): return f"name={name};image={os.path.join(N3, fname)};expect={expect}"
S = "a printed page of a typed transcription (typewriter face) of a cemetery burial register, English"
Q = ("This crop is part of a printed page from a typed transcription of a cemetery burial register, an alphabetical list of burials, "
     "one entry per line with the fields separated by semicolons. List EVERY entry in the crop whose surname is Moore, in order, and for "
     "each give the given name or names, the burial number and the date exactly as printed. Then say whether the first line and the last "
     "line of the crop are complete or cut off.")
RUNS = [
 ("n3-moore-p66", "356_Fairview_register_SIGS_vol2_p66_Moore_block.jpg", "0,960,1024,303", [ctl("a", "ctl356_milligan_x3.jpg", "Milligan"), ctl("b", "ctl356_priscilla_x3.jpg", "Priscilla")]),
 ("n3-moore-p67", "357_Fairview_register_SIGS_vol2_p67_Moore_block.jpg", "0,53,1085,283", [ctl("a", "ctl357_morrill_x3.jpg", "Morrill"), ctl("b", "ctl357_michael_x3.jpg", "Michael")]),
]
for tid, img, region, controls in RUNS:
    cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask", "--id", tid, "--image", os.path.join(MED, img),
           "--region", region, "--scale", "2", "--question", Q, "--script", S, "--reader", "claude-opus"]
    for c in controls: cmd += ["--control", c]
    r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1500)
    print(f"=== {tid} / claude-opus rc={r.returncode}", flush=True); print(r.stdout, flush=True)
    if r.stderr.strip(): print("--stderr--"); print(r.stderr[-1500:], flush=True)
