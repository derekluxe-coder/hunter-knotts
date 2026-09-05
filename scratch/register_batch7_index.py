# -*- coding: utf-8 -*-
"""4 Sep (scheduled run), batch 7: the 03168 index p.5 Brünner households read.

Controlled engine read (controls passed, tier SINGLE, one opus vote) of the
right page of Matricula 03168 frame 01_0004 = index p.5 (calibration E0075).
Six Brünner households letter-by-letter, incl. Johannes/Margareth and
Johannes/Maria — matching ahn 1320/1321 structure (shepherd's wives in the
1749 vs 1751 entries) and the Peter-two-wives pattern the index is known to
carry (E0074). Attribute-grade only: same-name matches, no links extended.
"""
import json, io, hashlib, os
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
M293 = "media/293_Familienbuch_index_p4-5_03168_01_0004_full_frame.jpg"

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(src).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]

SHA293 = add_media(os.path.join(WS, "scratch", "matricula", "03168_01_0004.jpg"), os.path.basename(M293))
print("media/293 written, sha", SHA293)

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
assert not any(s["id"] == M293 for s in S), "293 already registered"
S.append({"id": M293, "image": M293, "thumb": "mediacat/293_t.jpg", "on_server": True,
 "caption": ("Humprechtshausen Familienbuch surname index, pp.4-5 (Matricula 03168 frame 01_0004; page "
   "calibration per E0075: index pp.1-48, household sheets from p.49). Page 5 (right half) read 4 Sep 2026 "
   "in three controlled bands (controls passed, native resolution): SIX Brünner households — Johannes/Margareth; "
   "Lorenz/Kunigunde Bäutlein/Susanna Appelt; Nicolaus/Barbara Mohr; Nicolaus/Kath.Marg.Nöller/Magdal.Schmaus; "
   "JOHANNES/MARIA; Joh.Peter/Marg.Näglein/A.Maria Kaiser — each citing FAMILIENTAFEL numbers (NOT pages; "
   "E0075/E0104). NOTE: media/221's 'page 6' label predates the E0075 calibration; its four households are "
   "p.4 content of this same frame."),
 "repository": "Diözesanarchiv Würzburg via Matricula Online, 03168 (Humprechtshausen Familienbuch ca.1720-1885), frame 01_0004",
 "citation": "Familienbuch Humprechtshausen, Namensregister p.5; Matricula 03168 frame 01_0004, right page; read in three native-resolution bands through the controlled engine (Georgi control passed), 4 Sep 2026.",
 "transcription": None,
 "attached_to": ["I6EE7E3B5E3"],
 "verified_against_image": "Controlled engine read tg2-idx0004-band1/2/3 (controls passed; band3 decisive, medium confidence; tier SINGLE — one vote)."})
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
E.append({"event_id": "E0232", "type": "index_entry", "person_ahn": 1320,
 "person_name": "Joannes Brünner, shepherd of Humprechtshausen",
 "date": None, "date_precision": None, "place": "Humprechtshausen", "source_ids": [M293],
 "confidence": "PROBABLE",
 "reading_id": "E0232-03168-index-johannes-entries",
 "basis": ("Family-book index p.5, controlled band read 4 Sep: 'Brünner Johannes / Margareth' and "
   "Brünner Johannes / Maria' appear as separate entries in a run of six Brünner households. The Johannes/Maria "
   "pair matches ahn 1320/1321 as named in Petrus's OWN 1751 marriage entry (father Joannes, mother Maria); the "
   "Johannes/Margareth pair matches the 1749 Anna entry's mother (Margaretha). Read together with E0074's "
   "Peter-two-wives pattern, the most economical reading is ONE Johannes (the shepherd) indexed with both wives "
   "— Margaretha (d. between 1749 and 1751) then Maria — but that is an inference; the index alone does not say "
   "the two entries are one man. Attribute-grade: nothing here extends a link."),
 "quote": ("index p.5: 'Brüner Johannes / Margareth. — 20. 26. 51. 105. 132. 145. 156. / 37. 67. 76. 104. 105[?]. "
   "143. 155. 158. 21.' || 'Brüner Johannes / Maria — 21. 17[?]. etc. 28. ff. 67. 79. 0[?]09[?].' (numbers are "
   "FAMILIENTAFEL citations, not pages — E0075/E0104)"),
 "note": ("Controlled read, tier SINGLE (one opus vote, controls passed, medium confidence). The four OTHER "
   "households on p.5 (Lorenz; Nicolaus×2; Joh.Peter) are collateral context for the village's Brünner cluster — "
   "the two-Johanneses/two-wives structure is exactly what C040's resolution handled for the father and must NOT "
   "be over-read for the wives. Tafel-number→sheet mapping remains UNSOLVED (E0104's three hypotheses all failed)."),
 "read_by": "controlled engine reads tg2-idx0004-band1/2/3 (Georgi control passed in each), native resolution, 4 Sep 2026"})
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [1320]:
        p["source_ids"] = (p.get("source_ids") or []) + [M293]
        p["notes"] = (p.get("notes") or []) + ["4 SEP 2026: family-book index p.5 read in controlled bands — 'Johannes/Margareth' and 'Johannes/Maria' both present among six Brünner households (E0232, PROBABLE attribute; Tafel citations 20/26/51/... and 21/17[?]/28/67/79). GENERATION XII ROUTE now determinate: the shepherd's OWN marriage (~1720s, before 1749) sits in 03159's marriage section (E0112 located pp.14-15 = 1702-03); a marriage entry names BOTH sets of parents in full — one document fills slots 2640-2643 including Maria's maiden name."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
W, H = 3341, 2676
x, y, w, h = 1690, 1720, 1651, 956
R.append({"reading_id": "E0232-03168-index-johannes-entries", "image": M293, "image_sha256": SHA293,
 "box_fractional": [round(x / W, 4), round(y / H, 4), round((x + w) / W, 4), round((y + h) / H, 4)], "scale": 1,
 "text_read": ("Band 3 (y1720-2676, right page = index p.5), LEFT column, six consecutive entries, all "
   "B-r-ü-n-n-e-r: 1. Johannes/Margareth — 20. 26. 51. 105. 132. 145. 156. / 37. 67. 76. 104. 105[?]. 143. 155. 158. 21. "
   "2. Lorenz/Kunigunde Bäutle[in]/Susanna Appelt — 20. 51. it. 21. ff. 3. Nicolaus/Barbara Mohr — 20. 1. ff. "
   "4. Nicolaus/Kath.Marg.Nöller/Magdal.Schmaus — 20. 156. item. 5. Johannes/Maria — 21. 17[?]. etc. 28. ff. 67. 79. 0[?]09[?]. "
   "6. Joh.Peter/Marg.Nä[?]glein/A.Maria Kaiser — 21. Net[c?]. 20. ff. RIGHT column: B-entries, none B-r-u (Bayer, "
   "Burkhardt, Ba[?]nach, Bahl[?]eller, Bäutlein, Bayer)."),
 "note": ("Controlled read (Georgi word control passed; tier SINGLE — one opus vote, medium confidence). Bands 1-2 "
   "(y0-1760) contained Böhm/Brückner/Bäunlein/Barthel/Baunach/Brücker/Bauer entries — no further Brünner. Umlaut "
   "over u consistent in all six; surname stem legible every row; digits atop ruled lines marked [?].")})
json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))
print("DONE batch 7 registration — run publish.py --deploy next")
