# -*- coding: utf-8 -*-
"""3 Sep, batch 9 (this session): TRACK H — the 1840 census of Thomas Hunter.
- media/276: full-resolution capture of 1840 U.S. census p.237 (roll M704 116),
  Jessamine Co., Ky., Ancestry image 4410654_00479 (tile-stitched).
- E0227 census household event for ahn 64 (PROBABLE, two agreeing indexes:
  Ancestry 8057 record 1272652 + FS ark 1:1:XHY9-7LT; row-level image read
  honestly unresolved at capture zoom — two controlled reads recorded).
- KEY FACT: Thomas Hunter 40-49 in 1840 -> born 1791-1800 (E0036 tightened);
  wife 40-49; 8 children under 20; 4 in agriculture; 1 over-20 illiterate.
- Neighbor observation: row 23 of the same page reads THOMAS RENFRO (decisive,
  controls passed) — the Rentfroe kin (Polly Rentfroe m. Thomas Hunter 1822)
  living beside/near the Hunters in Jessamine in 1840. Kin-lead, not a claim.
"""
import json, io, hashlib, os
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
M276 = "media/276_Hunter_Thomas_1840_census_JessamineKY_p237_full.jpg"

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(os.path.join(WS, "scratch", src)).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]

SHA276 = add_media("hunter_thomas_1840_census_p237.jpg", os.path.basename(M276))
print("media/276 written")

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
S.append({"id": M276, "image": M276, "thumb": "mediacat/276_t.jpg", "on_server": True,
 "caption": ("THE 1840 CENSUS PAGE ITSELF (full-resolution tile-stitched capture) &#183; Jessamine "
   "County, Kentucky, stamped p.237, roll M704-116: THOMAS HUNTER&#8217;S HOUSEHOLD — free white "
   "males 2 under 5, 1 aged 5-9, 1 aged 10-14, 2 aged 15-19, 1 aged 40-49 (THOMAS: born 1791-1800); "
   "free white females 1 aged 5-9, 1 aged 10-14, 1 aged 40-49 (his wife); 4 persons in agriculture; "
   "1 white person over 20 who cannot read and write; total 10 persons, no slaves. ROW 23 of the same "
   "page, read decisively: THOMAS RENFRO — the Rentfroe kin living in the same neighborhood."),
 "repository": "NARA M704 roll 116, p.237 via Ancestry collection 8057 (1840 U.S. Federal Census), image 4410654_00479; FS index ark 1:1:XHY9-7LT (FHL film 0007828)",
 "citation": "1840 U.S. Census, Jessamine Co., Ky., p.237 (stamped), roll M704-116: Thomas Hunter household; Ancestry record 1272659-family row 1272652, image captured full-resolution; FS ark:/61903/1:1:XHY9-7LT; 3 Sep 2026.",
 "transcription": None,
 "attached_to": ["I4670F9FD45"],
 "verified_against_image": "Two controlled engine reads of the page (name column scan; row-23 decisive) — the ROW-LEVEL digits were honestly UNRESOLVED at capture zoom; the bracket transcription rests on the two independently agreeing indexes (Ancestry 1272652 and FS XHY9-7LT). The page image is in the record for a future higher-zoom row read."})
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
byid = {e.get("event_id"): e for e in E}
E.append({"event_id": "E0227", "type": "census", "person_ahn": 64, "person_name": "Thomas Hunter",
 "date": "1840", "date_precision": "year", "place": "Jessamine County, Kentucky",
 "source_ids": [M276], "confidence": "PROBABLE",
 "basis": ("The 1840 federal census (p.237, roll M704-116): Thomas Hunter's household counted 10 free "
     "white persons — males 2 under 5, 1 (5-9), 1 (10-14), 2 (15-19), 1 (40-49 = Thomas himself); "
     "females 1 (5-9), 1 (10-14), 1 (40-49 = his wife); 4 in agriculture; 1 over-20 illiterate; no slaves. "
     "Transcribed identically by the Ancestry and FamilySearch indexes; the page image is in the record "
     "(media/276) — the row-level tally digits did not resolve at capture zoom (two controlled reads "
     "recorded), so the grade is PROBABLE, index-based, image attached."),
 "quote": "Free White Persons — Males: Under 5: 2 · 5-9: 1 · 10-14: 1 · 15-19: 2 · 40-49: 1; Females: 5-9: 1 · 10-14: 1 · 40-49: 1; agriculture 4; cannot read/write 1; total 10",
 "note": "THE BIRTH BRACKET: 40-49 on 1 Jun 1840 = born between mid-1790 and mid-1800 — E0036's 'abt 1800' now has a census bracket. The 15-19 males include Richmond (ahn 32, b. ~1825, who was 15). Row 23 of the same page: THOMAS RENFRO (decisive read, controls passed) — Rentfroe kin in the same neighborhood.",
 "read_by": "two controlled engine reads (name-column scan + row-23 decisive) — tallies unresolved; indexes agree"})
byid["E0036"]["note"] = str(byid["E0036"].get("note") or "") + (" || 3 SEP 2026: the 1840 census tightens the birth estimate — Thomas was 40-49 on 1 Jun 1840, i.e. born 1791-1800 (media/276, E0227).")
byid["E0036"]["source_ids"] = (byid["E0036"].get("source_ids") or []) + [M276]
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("id") == "I4670F9FD45":
        p["source_ids"] = (p.get("source_ids") or []) + [M276]
        p["notes"] = (p.get("notes") or []) + [
            "3 SEP 2026 — THE 1840 CENSUS (media/276, E0227): household of 10 in Jessamine County — himself 40-49 (BORN 1791-1800), wife 40-49, EIGHT children under 20 (2 boys under 5, boys 5-9 / 10-14 / two 15-19, girls 5-9 and 10-14), 4 in agriculture, 1 over-20 illiterate. NEIGHBOR: Thomas RENFRO at row 23 of the same page (decisive read) — the Rentfroe connection (his wife Polly née Rentfroe, m. 1822 Madison Co.) visible in the census geography itself. Next routes for his parents stand: Jessamine deeds/probate (FS catalog), the Madison-Co. Hunter cohort (John/Harmon-era wills), KY land grants and tax lists."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons updated")

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
R.append({"reading_id": "E0227-1840-census-p237", "image": M276, "image_sha256": SHA276,
 "box_fractional": [0.0, 0.0, 1.0, 1.0], "scale": 1,
 "text_read": "1840 census p.237 Jessamine Co. Ky. — name-column scan: UNRESOLVED at capture zoom (page-level handwriting faint); row-23 band decisive: 'Thomas Renfro' (R-initial with descending flourish — NOT Hunter); right strip = female tally columns. Household brackets rest on the agreeing Ancestry/FS indexes: M<5:2, M5-9:1, M10-14:1, M15-19:2, M40-49:1; F5-9:1, F10-14:1, F40-49:1; total 10.",
 "note": "Two controlled reads recorded (controls passed both): the Hunter row's own tally digits remain honestly unread at this zoom — the page image is registered for a future higher-magnification row read (zoom the viewer before capture). The Renfro row-23 read is decisive."})
json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))
print("DONE batch 9")
