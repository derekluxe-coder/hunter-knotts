# -*- coding: utf-8 -*-
"""Test two candidate transcriptions of media/339 against the laptop's tesseract (ocrcheck.check) before committing one."""
import json, sys, os
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import ocrcheck
src = json.load(open(os.path.join(WS, "record", "sources.json"), encoding="utf-8"))
S = {s["id"]: s for s in src}
base = S["media/339_1850_census_Davie_NC_p82_Graves_hh555.jpg"]
HEAD = ("SCHEDULE I.-Free Inhabitants in [blank] in the County of Davie State of North Carolina enumerated by me, on the 5d [5th] "
        "day of September 1850. Burgess Gaither Ass't Marshal · [82 / stamped 411] · [printed column headings:] ")
HORIZ = ("3 The Name of every Person whose usual place of abode on the first day of June, 1850, was in this family · DESCRIPTION · "
         "7 Profession, Occupation, or Trade of each Male Person over 15 years of age · 9 PLACE OF BIRTH, Naming the State, Territory, "
         "or Country · 13 Whether deaf and dumb, blind, insane, idiotic, pauper, or convict · ")
ROT = ("1 Dwelling-houses numbered in the order of visitation · 2 Families numbered in the order of visitation · 4 Age · 5 Sex · 6 Color, "
       "White, black, or mulatto · 8 Value of Real Estate owned · 10 Married within the year · 11 Attended School within the year · 12 "
       "Persons over 20 y'rs of age who cannot read & write · ")
MARGIN = ("[left margin: the right edge of the preceding sheet - State / Ass't Marshal. / Whether deaf and dumb, blind, insane, idiotic, "
          "pauper, or convict. / 13] · ")
LINES = ("[line 16] 555 555 George W. Graves 50 M [blank] Farmer 250 Davie County · [17] Margaret 56 F [ditto] [col. 12 marked /; col. 13 "
         "marked with a check, as on nine other lines of the page] · [18] Jacob 22 M [ditto = Farmer] [ditto = Davie County] · [line 19] "
         "556 556 John Turner 48 M Farmer 650 [ditto]")
cands = {
  "A_full": HEAD + ROT + HORIZ + MARGIN + LINES,
  "B_horiz_only": HEAD + HORIZ + "[the narrow columns 1, 2, 4, 5, 6, 8, 10, 11, 12 carry rotated printed labels] · " + MARGIN + LINES,
  "C_current": base.get("transcription") or "",
}
for k, t in cands.items():
    s = dict(base); s["transcription"] = t
    r = ocrcheck.check(s)
    print(k, "legible=", r[0], "agree=", round(r[1], 3), {kk: r[2][kk] for kk in ("ocr_words", "claimed_tokens", "matched")}, flush=True)
m = ocrcheck.ocr(ocrcheck.find_image(base["image"]))
print("OCR SAMPLE:", m[:1500])
