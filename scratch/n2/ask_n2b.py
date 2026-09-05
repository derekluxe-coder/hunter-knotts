# -*- coding: utf-8 -*-
"""5 Sep 2026, late afternoon (lane C): blind controlled reads of William H. Stephens' 1910 certificate (media/338),
handwritten throughout. Controls 'Widowed' and 'England' (birthplace of deceased), same hand, pre-scaled x2."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
N2 = os.path.join(WS, "scratch", "n2")
IMG = os.path.join(WS, "snap", "main", "media", "338_Stephens_William_H_1910_Indiana_death_certificate.jpg")
def ctl(name, fname, expect): return f"name={name};image={os.path.join(N2, fname)};expect={expect}"
C = [ctl("w", "ctl338_widowed_x2.jpg", "Widowed"), ctl("e", "ctl338_england_x2.jpg", "England")]
S = "a 1910 Indiana death certificate, handwritten entries in English cursive on a typed form"
RUNS = [
 ("m338-father-name", "1400,1700,1100,130", 2, "This crop is the handwritten entry in the NAME OF FATHER field of a 1910 death certificate. Transcribe it letter by letter, given name then surname; describe the strokes before naming each letter; mark every letter that will not resolve.", ("claude-opus", "claude-sonnet")),
 ("m338-mother-name", "1350,1935,1150,145", 2, "This crop is the handwritten entry in the MAIDEN NAME OF MOTHER field of a 1910 death certificate. Transcribe it letter by letter, given name then surname; describe the strokes before naming each letter; mark every letter that will not resolve.", ("claude-opus", "claude-sonnet")),
 ("m338-fullname", "1900,730,1750,110", 2, "This crop is the handwritten FULL NAME entry of a 1910 death certificate. Transcribe it letter by letter, given name, middle initial, surname; mark every letter that will not resolve.", ("claude-opus",)),
 ("m338-dob", "1500,1035,900,100", 2, "This crop is the handwritten DATE OF BIRTH entry of a 1910 death certificate (month, day, year). Transcribe the month letter by letter and the day and year digit by digit; mark anything that will not resolve.", ("claude-opus",)),
 ("m338-occupation", "1350,2200,1150,130", 2, "This crop is the handwritten OCCUPATION OF DECEASED entry of a 1910 death certificate, two words. Transcribe letter by letter; mark every letter that will not resolve.", ("claude-opus",)),
 ("m338-wife-name", "1500,1450,1000,120", 2, "This crop is the handwritten NAME OF HUSBAND OR WIFE entry of a 1910 death certificate. Transcribe it letter by letter, given name then surname; mark every letter that will not resolve.", ("claude-opus",)),
]
only = set(sys.argv[1:])
for tid, region, scale, q, readers in RUNS:
    if only and tid not in only: continue
    for reader in readers:
        cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask", "--id", tid, "--image", IMG,
               "--region", region, "--scale", str(scale), "--question", q, "--script", S, "--reader", reader]
        for c in C: cmd += ["--control", c]
        r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1200)
        print(f"=== {tid} / {reader} rc={r.returncode}", flush=True); print(r.stdout, flush=True)
        if r.stderr.strip(): print("--stderr--"); print(r.stderr[-1500:], flush=True)
