# -*- coding: utf-8 -*-
"""Controlled reads of the two parent-name fields on media/321 (Mattie Elyza Word, 1922 Indiana
death certificate 35934). Same-hand controls: 'England' (birthplace of father), 'Alexandria'
(informant's address), 'Oct 20' (date of birth) — pre-scaled 4x. One target id per question."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
IMG = os.path.join(WS, "snap", "main", "media", "321_Word_Mattie_Elyza_1922_Indiana_death_certificate_35934.jpg")
N1 = os.path.join(WS, "scratch", "night1")
CTL_E = "name=e;image=" + os.path.join(N1, "ctl321_england_x4.jpg") + ";expect=England"
CTL_A = "name=a;image=" + os.path.join(N1, "ctl321_alexandria_x4.jpg") + ";expect=Alexandria"
CTL_O = "name=o;image=" + os.path.join(N1, "ctl321_oct20_x4.jpg") + ";expect=Oct"
SCRIPT = "a 1922 Indiana death certificate, typed form with handwritten entries in English cursive"
Q_F = ("This crop is the handwritten entry in the NAME OF FATHER field of a 1922 death certificate. "
       "Transcribe it letter by letter: first the given name, then the surname. Describe the strokes of "
       "each letter before naming it; note where a letter may be omitted or run together; mark every "
       "letter that will not resolve.")
Q_M = ("This crop is the handwritten entry in the MAIDEN NAME OF MOTHER field of a 1922 death certificate. "
       "Transcribe it letter by letter: first the given name, then the surname. Describe the strokes of "
       "each letter before naming it; note where a letter may be omitted or run together; mark every "
       "letter that will not resolve.")
RUNS = [("m321-father-name", "300,600,260,65", Q_F), ("m321-mother-name", "300,685,300,60", Q_M)]
for tid, region, q in RUNS:
    for reader in ("cowork-fable", "cowork-opus"):
        cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask", "--id", tid,
               "--image", IMG, "--region", region, "--scale", "4", "--question", q, "--script", SCRIPT,
               "--control", CTL_E, "--control", CTL_A, "--control", CTL_O, "--reader", reader]
        r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        print(f"=== {tid} / {reader} rc={r.returncode}"); print(r.stdout)
        if r.stderr.strip(): print("--stderr--"); print(r.stderr)
