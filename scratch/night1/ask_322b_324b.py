# -*- coding: utf-8 -*-
"""Second round on media/322 (now the FULL-RESOLUTION tile capture, 3959x2919) after the first
round VOIDed on the 'Farmer' control (the stitched screenshot was too soft for pencil).
Controls in certain words only: 'Madison' (ink) and 'Boone' (pencil, township). Plus the
missing 1850 census line 5 (David Birkinbine, head of household 42) on media/324."""
import subprocess, sys, os
WS = r"C:\Users\derek\hunter-knotts"
N1 = os.path.join(WS, "scratch", "night1")
IMG322 = os.path.join(WS, "snap", "main", "media", "322_Birkinbine_Nathaniel_1912_Indiana_death_certificate.jpg")
IMG324 = os.path.join(WS, "snap", "main", "media", "324_1850_census_Jefferson_Twp_Henry_IN_lines1-25_Birkinbine_hh42_detail.jpg")
C322 = ["name=m;image=" + os.path.join(N1, "ctl322f_madison_x2.jpg") + ";expect=Madison",
        "name=b;image=" + os.path.join(N1, "ctl322f_boone_x2.jpg") + ";expect=Boone"]
C324 = ["name=f;image=" + os.path.join(N1, "ctl324_farmer_x4.jpg") + ";expect=Farmer",
        "name=c;image=" + os.path.join(N1, "ctl324_catharine_x4.jpg") + ";expect=Catharine"]
S322 = "a 1912 Indiana death certificate, typed form with handwritten entries (pencil) in English cursive"
S324 = "an 1850 United States census population schedule (Indiana), handwritten in English cursive"
RUNS = [
 ("m322-father-name-fullres", IMG322, "1230,1670,990,140", 2, S322, C322,
  "This crop is the handwritten pencil entry in the NAME OF FATHER field of a 1912 death certificate. Transcribe it letter by letter, given name then surname; describe the strokes before naming each letter; mark every letter that will not resolve."),
 ("m322-mother-name-fullres", IMG322, "1250,1925,800,120", 2, S322, C322,
  "This crop is the handwritten pencil entry in the MAIDEN NAME OF MOTHER field of a 1912 death certificate. Transcribe it letter by letter, given name then surname; describe the strokes before naming each letter; mark every letter that will not resolve."),
 ("m324-hh42-line5", IMG324, "40,88,900,46", 3, S324, C324,
  "This crop holds ONE line (possibly with slivers of the lines above and below) of an 1850 census population schedule: columns dwelling no., family no., name, age, sex, color, occupation, value of real estate, birthplace. Transcribe the line in full, letter by letter for the name, occupation and birthplace, digit by digit for the numbers. Mark every letter or digit that will not resolve."),
]
for tid, img, region, scale, script, ctls, q in RUNS:
    for reader in ("cowork-fable", "cowork-opus"):
        cmd = [sys.executable, os.path.join(WS, "tools", "reading_engine.py"), "ask", "--id", tid, "--image", img,
               "--region", region, "--scale", str(scale), "--question", q, "--script", script, "--reader", reader]
        for c in ctls: cmd += ["--control", c]
        r = subprocess.run(cmd, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        print(f"=== {tid} / {reader} rc={r.returncode}"); print(r.stdout)
        if r.stderr.strip(): print("--stderr--"); print(r.stderr)
