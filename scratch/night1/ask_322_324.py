# -*- coding: utf-8 -*-
"""Controlled reads: media/322 (Nathaniel Birkinbine 1912 death certificate) parent fields, and
media/324 (1850 census, Jefferson Twp, Henry Co., household 42) lines 5-7. Same-hand controls."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
N1 = os.path.join(WS, "scratch", "night1")
IMG322 = os.path.join(WS, "snap", "main", "media", "322_Birkinbine_Nathaniel_1912_Indiana_death_certificate.jpg")
IMG324 = os.path.join(WS, "snap", "main", "media", "324_1850_census_Jefferson_Twp_Henry_IN_lines1-25_Birkinbine_hh42_detail.jpg")
C322 = ["name=m;image=" + os.path.join(N1, "ctl322_madison_x3.jpg") + ";expect=Madison",
        "name=f;image=" + os.path.join(N1, "ctl322_farmer_x3.jpg") + ";expect=Farmer"]
C324 = ["name=f;image=" + os.path.join(N1, "ctl324_farmer_x4.jpg") + ";expect=Farmer",
        "name=c;image=" + os.path.join(N1, "ctl324_catharine_x4.jpg") + ";expect=Catharine"]
S322 = "a 1912 Indiana death certificate, typed form with handwritten entries in English cursive"
S324 = "an 1850 United States census population schedule (Indiana), handwritten in English cursive"
RUNS = [
 ("m322-father-name", IMG322, "470,655,440,65", 4, S322, C322,
  "This crop is the handwritten entry in the NAME OF FATHER field of a 1912 death certificate. Transcribe it letter by letter, given name then surname; describe the strokes before naming each letter; mark every letter that will not resolve."),
 ("m322-mother-name", IMG322, "470,765,380,55", 4, S322, C322,
  "This crop is the handwritten entry in the MAIDEN NAME OF MOTHER field of a 1912 death certificate. Transcribe it letter by letter, given name then surname; describe the strokes before naming each letter; mark every letter that will not resolve."),
 ("m324-hh42-lines5-7", IMG324, "40,112,900,70", 3, S324, C324,
  "This crop holds THREE consecutive lines of an 1850 census population schedule (columns: dwelling no., family no., name, age, sex, color, occupation, value of real estate, birthplace). Transcribe each line in full, letter by letter for the names and birthplaces, digit by digit for the ages; a ditto mark means 'same as above'. Mark every letter or digit that will not resolve."),
]
for tid, img, region, scale, script, ctls, q in RUNS:
    for reader in ("cowork-fable", "cowork-opus"):
        cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask", "--id", tid, "--image", img,
               "--region", region, "--scale", str(scale), "--question", q, "--script", script, "--reader", reader]
        for c in ctls: cmd += ["--control", c]
        r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        print(f"=== {tid} / {reader} rc={r.returncode}"); print(r.stdout)
        if r.stderr.strip(): print("--stderr--"); print(r.stderr)
