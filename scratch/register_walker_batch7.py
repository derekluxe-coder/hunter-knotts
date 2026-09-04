# -*- coding: utf-8 -*-
"""3 Sep, batch 7 (this session): the Walker family master-key run.
- media/267: Samuel Walker's OWN 1944 Kentucky death certificate (full-res
  tile-stitched from Ancestry 1222 KYVR_7020657-2144): d. 15 Aug 1944
  Jessamine Co., age 76, farmer, b. Jessamine Co.; father WILLIAM WALKER,
  mother POLLY MURPHY; informant Lewis Walker of Nicholasville.
- P0174 Samuel Walker (1868-1944) NEW PERSON: son of ahn 34 x ahn 35,
  brother of Martha Ellen Walker (ahn 17). Wife Betty Short.
- E0223 marriage ahn 34: William W. Walker x Mary Murphy, 28 Jun 1855,
  Jessamine Co. (FS county-marriages index ark 1:1:Q284-LY8Z; image_pending).
- E0224 death + E0225 parentage for Samuel (CONFIRMED, engine read).
- C030 extended: the 1855 marriage age (22 -> b. ~1833) discriminates the
  Polly-age positions.
- FAG index detail: William W. Walker buried POLLARD, Jessamine Co.
"""
import json, io, hashlib, os
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
M267 = "media/267_Walker_Samuel_1944_Kentucky_death_certificate.jpg"

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(src).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]

SHA267 = add_media(os.path.join(WS, "scratch", "samuel_walker_1944_cert.jpg"), os.path.basename(M267))
print("media/267 written")

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
S.append({"id": M267, "image": M267, "thumb": "mediacat/267_t.jpg", "on_server": True,
 "caption": ("READ 3 Sep (controlled engine read, controls passed) &#183; SAMUEL WALKER&#8217;S OWN KENTUCKY "
   "DEATH CERTIFICATE: died 15 August 1944, Jessamine County, Kentucky, aged 76, farmer, born Jessamine "
   "County; FATHER WILLIAM WALKER (born Kentucky), MOTHER POLLY MURPHY (born Kentucky); informant Lewis "
   "Walker of Nicholasville (relationship unstated on the certificate); File No. 1862[0/9] (engine read "
   "18620, FS index 18629 — one digit unresolved). A BROTHER of Martha Ellen Walker (ahn 17), and the "
   "state&#8217;s own paper naming the William Walker x Polly Murphy union."),
 "repository": "Kentucky Department for Libraries and Archives via Ancestry collection 1222 (Kentucky, U.S., Death Records, 1852-1965), image KYVR_7020657-2144; FS index ark 1:1:N9HD-BYG (Kentucky, Deaths, 1911-1967)",
 "citation": "Kentucky death certificate, Samuel Walker, 15 Aug 1944, Jessamine Co., Ky.; Ancestry collection 1222 record 1181329, image KYVR_7020657-2144; FS ark:/61903/1:1:N9HD-BYG; captured full-resolution (tile-stitched) and read through the controlled engine, 3 Sep 2026.",
 "transcription": None,
 "attached_to": ["P0174", "IC417633DF0", "I0515A2BB4A"],
 "verified_against_image": "Controlled engine read walker-samuel-1944-cert-top (controls passed) + FS and Ancestry indexes (record 1181329: d. 15 Aug 1944 Jessamine; father William; mother Polly Murphy; spouse Betty Short)."})
S.append({"id": "fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index", "image_pending": True,
 "caption": ("INDEX, IMAGE PENDING (DEBT) &#183; THE 1855 MARRIAGE OF WILLIAM W. WALKER AND MARY MURPHY, read "
   "in full from the FamilySearch record page 3 Sep 2026: Wm Walker, 24 (b. ~1831), groom, x Mary Murphy, 22 "
   "(b. ~1833), bride, married 28 June 1855, Jessamine County, Kentucky. Second index (Kentucky, Marriages, "
   "1785-1979): same date, birth 1831. The IMAGE (bond/certificate, FS film 3:1:3QSQ-G9XF-JYWZ; also Ancestry "
   "collection 61372 browse) is the debt. The marriage age 22 is the earliest PRIMARY age on record for "
   "Mary/Polly Murphy and feeds C030."),
 "repository": "FamilySearch, Kentucky, County Marriages, 1786-1965 (collection 1804888), ark 1:1:Q284-LY8Z",
 "citation": "Kentucky County Marriages: Wm Walker x Mary Murphy, 28 Jun 1855, Jessamine Co.; FamilySearch ark:/61903/1:1:Q284-LY8Z (read in-session 3 Sep 2026); corroborating index Kentucky, Marriages, 1785-1979 (same event).",
 "transcription": None,
 "attached_to": ["IC417633DF0", "I0515A2BB4A"],
 "verified_against_image": None})
json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
E.append({"event_id": "E0223", "type": "marriage", "person_ahn": 34, "person_name": "William W. Walker",
 "date": "1855-06-28", "date_precision": "day", "place": "Jessamine County, Kentucky",
 "source_ids": ["fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index"],
 "confidence": "PROBABLE", "spouse": "Mary Murphy",
 "basis": ("FamilySearch county-marriages index (ark 1:1:Q284-LY8Z): Wm Walker, 24, x Mary Murphy, 22, "
     "28 June 1855, Jessamine County. A second index (Kentucky, Marriages, 1785-1979) carries the same "
     "event. Image pending (debt) — both the bond and the register page are browsable (FS film "
     "3:1:3QSQ-G9XF-JYWZ; Ancestry 61372)."),
 "quote": "Wm Walker 24 · Mary Murphy 22 · married 28 Jun 1855 · Jessamine, Kentucky",
 "note": "THE AGES ARE THE FIND: 24 -> b. ~1831 (matches the stone's 18 Jul 1832 within a year); 22 -> b. ~1833 for Mary — which sits beside the chart's 1831 and against the 1850 census Polly-13 (C030) and the stone's 1839.",
 "read_by": "record page read in-session 3 Sep 2026 (indexes; image pending)"})
E.append({"event_id": "E0224", "type": "death", "person_id": "P0174", "person_name": "Samuel Walker",
 "person_ahn": None, "date": "1944-08-15", "date_precision": "day",
 "place": "Jessamine County, Kentucky", "source_ids": [M267],
 "confidence": "CONFIRMED", "reading_id": "E0224-samuel-1944-cert",
 "single_source_reason": "His own death certificate, controlled-read (controls passed); both the FS and Ancestry indexes of the same certificate independently list 15 Aug 1944, Jessamine.",
 "basis": "His own 1944 Kentucky death certificate (media/267): died 15 August 1944, Jessamine County, aged 76 (arithmetically exact against birth ~1868), farmer, born Jessamine County.",
 "quote": "d. Aug 15 1944, Jessamine Co., Ky. · age 76 · farmer · b. Jessamine Co.",
 "note": "Cause of death and lower fields honestly unresolvable at this resolution (bottom-half engine read returned 'unresolvable'). File number digit: engine read 18620, FS index 18629 — one digit unresolved.",
 "read_by": "controlled engine read walker-samuel-1944-cert-top, controls passed, 3 Sep 2026"})
E.append({"event_id": "E0225", "type": "parentage", "person_id": "P0174", "person_name": "Samuel Walker",
 "person_ahn": None, "date": "1944-08-15", "date_precision": "day", "place": None,
 "source_ids": [M267], "confidence": "CONFIRMED",
 "parents": ["William Walker", "Polly Murphy"],
 "reading_id": "E0224-samuel-1944-cert",
 "single_source_reason": "His own death certificate naming both parents — the primary record of his parentage; FS and Ancestry indexes independently list father William, mother Polly Murphy, spouse Betty Short.",
 "basis": "His own certificate names father William Walker (born Kentucky) and mother Polly Murphy (born Kentucky). This is a SECOND CHILD of the William Walker x Polly Murphy union named by a state record — Martha Ellen (ahn 17) being the first — and the earliest primary record naming the union's parents' birthplaces (both Kentucky).",
 "quote": "father William Walker (Ky) · mother Polly Murph[y] (Ky)",
 "note": "Informant Lewis Walker of Nicholasville — relationship unstated; a lead for further children of the union, not a claim.",
 "read_by": "controlled engine read walker-samuel-1944-cert-top, controls passed, 3 Sep 2026"})
json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
byid = {p.get("id"): p for p in P}
P.append({"id": "P0174", "ahn": [], "name": "Samuel Walker", "living": False,
 "life_string": "1868 – 15 Aug 1944 Jessamine Co., Ky.", "life_parsed": {"birth_year": 1868, "death_year": 1944},
 "father_id": "IC417633DF0", "mother_id": "I0515A2BB4A",
 "confidence": "CONFIRMED",
 "source_ids": [M267],
 "notes": ["3 SEP 2026 — FOUND AND SEALED BY HIS OWN CERTIFICATE: a son of William W. Walker (ahn 34) and Mary 'Polly' Murphy (ahn 35), brother of Martha Ellen Walker (ahn 17). His 1944 Kentucky death certificate (media/267, controlled read): d. 15 Aug 1944 Jessamine Co., aged 76, farmer, b. Jessamine Co.; wife Betty Short; informant Lewis Walker of Nicholasville (relationship unstated — a lead for further children). FS tree carries him as LXQL-Q86 (1868-1944) — tree data, never evidence."],
 "kin_raw": None, "page": {"id": "samuelw", "t": "p", "yr": "1868–1944", "src": "own 1944 KY death certificate (media/267)"}})
byid["IC417633DF0"]["source_ids"] = (byid["IC417633DF0"].get("source_ids") or []) + [M267, "fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index"]
byid["IC417633DF0"]["notes"] = (byid["IC417633DF0"].get("notes") or []) + [
 "3 SEP 2026 — THE 1855 MARRIAGE RECORD FOUND (index; image pending): Wm Walker, 24, x Mary Murphy, 22, 28 June 1855, Jessamine Co. (FS ark 1:1:Q284-LY8Z). His marriage age 24 -> b. ~1831, one year off the stone's 18 Jul 1832 — consistent. Also: the Find a Grave index places his burial at POLLARD, JESSAMINE COUNTY — the first location ever attached to the monument photograph (media/121), whose cemetery was previously unrecorded; FAG is secondary, so PROBABLE. HIS OWN 1908 DEATH RECORD: searched in every indexed KY collection (Ancestry 1222's 231 rows for William+Walker+1908; FS Kentucky Deaths and Burials 1843-1970 filtered to 1908; FS Deaths 1911-1967) — NO Jessamine County match; the county register film browse (FS/Ancestry browse, unindexed) is the remaining route. A second child of the union, Samuel (P0174), is now confirmed by certificate."]
byid["I0515A2BB4A"]["source_ids"] = (byid["I0515A2BB4A"].get("source_ids") or []) + [M267, "fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index"]
byid["I0515A2BB4A"]["notes"] = (byid["I0515A2BB4A"].get("notes") or []) + [
 "3 SEP 2026 — HER EARLIEST PRIMARY AGE: aged 22 at her 28 June 1855 marriage (FS county-marriages index) -> born ~1833. That sits beside the chart's 1831, and against both the 1850 census Polly-13 (C030's lead, b. ~1837) and the monument's 15 July 1839 (E0173). Four age positions now on record; none quietly adopted. Also named 'Polly Murphy (Ky)' as mother on son Samuel's 1944 certificate (media/267) — her birthplace KENTUCKY now stated by a primary record."]
byid["I2AA7435DC2"]["notes"] = (byid["I2AA7435DC2"].get("notes") or []) + [
 "3 SEP 2026 — A BROTHER FOUND: Samuel Walker (P0174, 1868-1944), named with the same parents (William Walker x Polly Murphy) by his own 1944 Kentucky death certificate. The union now has two children each sealed by a state record naming both parents."]
json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
R.append({"reading_id": "E0224-samuel-1944-cert", "image": M267, "image_sha256": SHA267,
 "box_fractional": [0.0, 0.0, 1.0, 0.56], "scale": 1,
 "text_read": "1944 Kentucky death certificate — Samuel Walker, M, W, age 76, farmer, b. Jessamine Co.[?] Ky, d. Aug 15 1944, father William Walker (Ky), mother Polly Murph[y?] (Ky), informant Lewis Walker of Nicholasville Ky; File No 1862[0/9], Reg Dist 770, Primary Reg 6208",
 "note": "Controlled read of the tile-stitched full-resolution capture (top half; controls passed). Bottom half (cause of death, burial, undertaker) returned 'unresolvable' in its own controlled run — honestly recorded. File number digit: read 18620 vs FS index 18629."})
json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
for c in C:
    if c.get("conflict_id") == "C030":
        c["evidence"] = (c.get("evidence") or []) + ["fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index"]
        c["note"] = str(c.get("note") or "") + (" || 3 SEP 2026 UPDATE — A NEW DISCRIMINATOR: the 1855 marriage index "
            "(ark 1:1:Q284-LY8Z) gives Mary Murphy's age as 22 at 28 June 1855 -> born ~1833. If the 1850 "
            "Polly-13 of the adjacent Murphy household were the bride, she would have been ~17-18 — possible "
            "but not what the clerk recorded. The marriage age supports a birth ~1831-1833 (beside the "
            "chart's 1831), NOT the census Polly's ~1837 and NOT the monument's 1839. The C030 adjacency "
            "lead is weakened, not killed: the certificate image (image_pending debt) will state her age "
            "again and may name a bondsman.")
json.dump(C, io.open(WS + r"\record\conflicts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("C030 extended")
print("DONE batch 7")
