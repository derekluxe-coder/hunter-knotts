# -*- coding: utf-8 -*-
"""3 Sep, batch 6: C025 CORE SETTLED + the two 'impossible' certificates imaged.
- media/264: William Lawson Hunter's OWN 1936 Indiana birth certificate
  (no. 46323, Local 510), full-res tile-stitched: b. 9 Nov 1936, 902 W.
  Madison St., Kokomo; father Eldo K. Hunter (36, potter, b. Howard Co.);
  mother Hazel B. BROUSE (36[?], b. Tipton Co.); 9 children born / 9 living.
- media/265: May Philomena Mehling's 1974 death certificate (debt closed).
- media/266: Harry N. Stephens' 1983 death certificate (debt closed).
- E0220 birth (ahn 4) + E0221 parentage (ahn 4) CONFIRMED -> the C025
  Derek->William->Eldo link now stands on the imaged certificate.
- C025 updated: BROUSE (as written 1936) vs Bouse (chart) — recorded.
- E0218/E0219 upgraded with the images; E0222 parentage for Harry N."""
import json, io, hashlib, os
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
M264 = "media/264_Hunter_William_Lawson_1936_Indiana_birth_certificate_46323.jpg"
M265 = "media/265_Mehling_May_Philomena_1974_Indiana_death_certificate.jpg"
M266 = "media/266_Stephens_Harry_N_1983_Indiana_death_certificate.jpg"

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(src).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400,400))
    im.convert("RGB").save(os.path.join(WS,"snap","main","mediacat", name.split("_")[0]+"_t.jpg"), quality=82)
    return hashlib.sha256(open(dst,"rb").read()).hexdigest()[:16]

SHA264 = add_media(os.path.join(WS,"scratch","ancestry_wlh_1936_birth_cert.jpg"), os.path.basename(M264))
SHA265 = add_media(os.path.join(WS,"scratch","ancestry_may_mehling_1974.jpg"), os.path.basename(M265))
SHA266 = add_media(os.path.join(WS,"scratch","ancestry_harryN_stephens_1983.jpg"), os.path.basename(M266))
print("media 264-266 written")

S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
S.append({"id": M264, "image": M264, "thumb": "mediacat/264_t.jpg", "on_server": True,
 "caption": ("C025 SETTLED BY THE CERTIFICATE ITSELF — READ 3 Sep (controlled engine read, controls "
   "passed) &#183; WILLIAM LAWSON HUNTER&#8217;S OWN INDIANA BIRTH CERTIFICATE, no. 46323 (Local 510): "
   "born November 9, 1936 at 902 W. Madison St., Kokomo, Howard County; father ELDOR K. HUNTER[?Eldo], "
   "36, white, born Howard Co., potter (10 years in the trade); mother HAZEL B. BROUSE, 36[?], white, "
   "born Tipton County, housewife; 9 children born, 9 living; attending physician L. M. [surname "
   "unresolved], Kokomo. Note the mother&#8217;s surname AS WRITTEN: BROUSE — see conflict C025."),
 "repository": "Indiana State Board of Health via Ancestry collection 60871 (Indiana, U.S., Birth Certificates, 1907-1944), image 40474_357235-01352",
 "citation": "Indiana birth certificate no. 46323 (Local 510), William Lawson Hunter, 9 Nov 1936, Kokomo, Howard Co.; Ancestry collection 60871 record 4521319, image 40474_357235-01352; captured full-resolution (tile-stitched) and read through the controlled engine, 3 Sep 2026.",
 "transcription": None,
 "attached_to": ["IE87B468678", "IF9EAC749E3", "I74E4007EF3"],
 "verified_against_image": "Controlled engine read c025-wlh-1936-birth-cert (controls passed) + Ancestry index row 4521319 (9 Nov 1936 Kokomo, Howard; parents Eldo K., Hazel B.)."})
S.append({"id": M265, "image": M265, "thumb": "mediacat/265_t.jpg", "on_server": True,
 "caption": ("READ 3 Sep (controlled engine read, controls passed) &#183; MAY PHILOMENA MEHLING&#8217;S "
   "OWN DEATH CERTIFICATE (Local No. 951 / State No. 74-041227): died 9 November 1974, Saint John&#8217;s "
   "Hospital, Alexandria, Madison County, Indiana; resident of 705 W. Madison St., Alexandria; housewife; "
   "born 1897 in Madison County; FATHER HARRY STEPHENS, MOTHER REBECCA BIRKINBINE; informant her son "
   "William Mehling (RR 9, Alexandria); buried 11 November 1974, Saint Joseph&#8217;s Cemetery, Elwood. "
   "This closes the image_pending debt on the index entry."),
 "repository": "Indiana State Board of Health via Ancestry collection 60716, image 45232_354254-01240",
 "citation": "Indiana death certificate, May Philomena Mehling, 9 Nov 1974, Alexandria, Madison Co.; Ancestry collection 60716 record 600414002, image 45232_354254-01240; captured full-resolution via the tile-descriptor route and read through the controlled engine, 3 Sep 2026.",
 "transcription": None,
 "attached_to": ["I0C6E658D1A", "I87BC081AB4", "IAD8B26FB12"],
 "verified_against_image": "Controlled engine read c050b (controls passed) + Ancestry index (record 600414002)."})
S.append({"id": M266, "image": M266, "thumb": "mediacat/266_t.jpg", "on_server": True,
 "caption": ("READ 3 Sep (controlled engine read, controls passed) &#183; HARRY N. STEPHENS&#8217; OWN "
   "DEATH CERTIFICATE: died 5 July 1983, Greene County General Hospital, Linton, Indiana, aged 83; born "
   "10 Aug 1899 Indiana; married to Ivey Opal (Briggs) Stephens; resident of 27 W. North St., Bloomfield; "
   "retired Maytag sales &#38; service; FATHER HARRY STEPHENS, MOTHER REBECCA ANN BURKENBINE; informant "
   "his wife; buried 9 July 1983, Prairie Chapel Cemetery, Bloomfield. Confirms the son of OUR Harry "
   "Stephens and Rebecca Birkenbine — and her surname spelled BURKENBINE."),
 "repository": "Indiana State Board of Health via Ancestry collection 60716, image 44494_350736-02262",
 "citation": "Indiana death certificate, Harry N. Stephens, 5 Jul 1983, Linton, Greene Co.; Ancestry collection 60716 record 603574019, image 44494_350736-02262; captured full-resolution and read through the controlled engine, 3 Sep 2026.",
 "transcription": None,
 "attached_to": ["P0173", "I87BC081AB4", "IAD8B26FB12"],
 "verified_against_image": "Controlled engine read c050c (controls passed; one earlier run voided on controls, concordant) + Ancestry index (record 603574019)."})
# retire the two debt entries
for s in S:
    if s["id"] == "ancestry:60716-600414002-May-Mehling-1974-death-cert-index":
        s["image_pending"] = False
        s["caption"] = s["caption"].replace("INDEX, IMAGE PENDING (DEBT)", "INDEX (image captured 3 Sep — see media/265)")
    if s["id"] == "ancestry:60716-603574019-Harry-N-Stephens-1983-death-cert-index":
        s["image_pending"] = False
        s["caption"] = s["caption"].replace("INDEX, IMAGE PENDING (DEBT)", "INDEX (image captured 3 Sep — see media/266)")
json.dump(S, io.open(WS + r"\record\sources.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
byid = {e.get("event_id"): e for e in E}
# E0139: the narrative-based birth event gets its document
byid["E0139"]["source_ids"] = (byid["E0139"].get("source_ids") or []) + [M264]
byid["E0139"]["basis"] = ("His own Indiana birth certificate no. 46323 (media/264, controlled read 3 Sep 2026): "
    "born 9 Nov 1936 at 902 W. Madison St., Kokomo, Howard County. Previously cited from the card narrative; now imaged.")
byid["E0139"]["read_by"] = "controlled engine read c025-wlh-1936-birth-cert at 1x full resolution, controls passed, 3 Sep 2026"
byid["E0139"]["note"] = str(byid["E0139"].get("note") or "") + (" ⚠ 3 SEP 2026: THE CERTIFICATE IS IN THE RECORD AT FULL RESOLUTION. "
    "The 2017 death certificate says Greentown while this says Kokomo — the birth record remains favoured (born AT HOME at 902 W. Madison St., Kokomo).")
E.append({"event_id":"E0220","type":"parentage","person_ahn":4,"person_name":"William Lawson Hunter",
 "date":"1936-11-09","date_precision":"day","place":None,"source_ids":[M264],
 "confidence":"CONFIRMED","parents":["Eldo K. Hunter","Hazel B. Brouse"],
 "reading_id":"E0220-wlh-1936-cert",
 "single_source_reason":"His own birth certificate naming both parents — the primary record of parentage; the Ancestry index independently lists the same parents (Eldo K., Hazel B.).",
 "basis":"His own Indiana birth certificate no. 46323: father Eldo K. Hunter (36, potter, born Howard County), mother Hazel B. Brouse (36[?], born Tipton County), 9 children born / 9 living. THIS IS THE DOCUMENT C025 ASKED FOR — the Derek->William->Eldo link now stands on the imaged certificate.",
 "quote":"father Eldo K. Hunter, 36, white, born Howard Co., potter · mother Hazel B. Brouse, 36[?], white, born Tipton Co., housewife · 9 children born / 9 living",
 "note":"THE MOTHER'S SURNAME AS WRITTEN IS 'BROUSE' — the chart publishes Bouse; recorded on C025, not silently corrected. The father's given name reads 'Eldor'[?] in one stroke set; index says Eldo K.",
 "read_by":"controlled engine read c025-wlh-1936-birth-cert, controls passed, 3 Sep 2026"})
# upgrade E0218/E0219 with the image
byid["E0218"]["source_ids"] = [M265]
byid["E0218"]["confidence"] = "CONFIRMED"
byid["E0218"].pop("single_source_reason", None)
byid["E0218"]["reading_id"] = "E0218-may-1974-cert"
byid["E0218"]["basis"] = ("Her own 1974 death certificate (media/265, controlled read, controls passed): father Harry "
    "Stephens, mother Rebecca Birkinbine — on the image itself, not only the index. Corroborated by the Ancestry index row 600414002.")
byid["E0218"]["read_by"] = "controlled engine read c050b at 1x full resolution, controls passed, 3 Sep 2026"
byid["E0219"]["source_ids"] = [M265]
byid["E0219"]["date"] = "1974-11-09"; byid["E0219"]["date_precision"] = "day"
byid["E0219"]["place"] = "Saint John's Hospital, Alexandria, Madison County, Indiana"
byid["E0219"]["confidence"] = "CONFIRMED"
byid["E0219"]["reading_id"] = "E0218-may-1974-cert"
byid["E0219"]["basis"] = ("Her own certificate: died 9 November 1974 at Saint John's Hospital, Alexandria; buried 11 November 1974, Saint Joseph's Cemetery, Elwood. The certificate's birth year (1897, Madison County) matches the card's 30 May 1897."
    " Single document but a certificate is the primary record of the death; index corroborates the year.")
byid["E0219"]["quote"] = "d. Nov 9 1974 at Saint John's Hospital (Alexandria, Madison Co., IN) ... buried St. Joseph's Cemetery, Elwood, IN, Nov 11 1974"
byid["E0219"]["read_by"] = "controlled engine read c050b, controls passed, 3 Sep 2026"
byid["E0219"]["single_source_reason"] = "A death certificate is the primary record of the death; the Ancestry index independently gives the same year (1974, record 600414002)."
# Harry N: parentage + death events
E.append({"event_id":"E0221","type":"parentage","person_id":"P0173","person_name":"Harry N. Stephens",
 "person_ahn":None,"date":"1983-07-05","date_precision":"day","place":None,"source_ids":[M266],
 "confidence":"CONFIRMED","parents":["Harry Stephens","Rebecca Ann Burkenbine"],
 "reading_id":"E0221-harryN-1983-cert",
 "single_source_reason":"His own death certificate naming both parents; the Ancestry index independently lists the same relatives (Harry, Rebecca Ann Burkenbine).",
 "basis":"His own 1983 death certificate (media/266, controlled read): father Harry Stephens, mother Rebecca Ann Burkenbine (Birkinbine). Documents that our Harry Stephens and Rebecca had a son Harry N. (10 Aug 1899 – 5 Jul 1983).",
 "quote":"father Harry Stephens · mother Rebecca Ann Burkenbine",
 "note":"Her surname spelled BURKENBINE here — one more spelling variant of Birkenbine/Burkenbine/Birkinbine for ahn 23.","read_by":"controlled engine read c050c, controls passed, 3 Sep 2026"})
E.append({"event_id":"E0222","type":"death","person_id":"P0173","person_name":"Harry N. Stephens",
 "person_ahn":None,"date":"1983-07-05","date_precision":"day",
 "place":"Greene County General Hospital, Linton, Greene County, Indiana","source_ids":[M266],
 "confidence":"CONFIRMED","reading_id":"E0221-harryN-1983-cert",
 "single_source_reason":"His own death certificate, controlled-read; age 83 is arithmetically exact against birth 10 Aug 1899.",
 "basis":"His own certificate: died 5 July 1983 at Greene County General Hospital, Linton; aged 83 (exact against 10 Aug 1899); buried 9 July 1983, Prairie Chapel Cemetery, Bloomfield.",
 "quote":"d. July 5, 1983 ... Greene County General Hospital, Linton ... buried Prairie Chapel Cemetery, Bloomfield",
 "note":"Widow Ivey Opal (Briggs) Stephens was the informant.","read_by":"controlled engine read c050c, controls passed, 3 Sep 2026"})
json.dump(E, io.open(WS + r"\record\events.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
for p in P:
    if p.get("ahn") == [4]:
        p["source_ids"] = (p.get("source_ids") or []) + [M264]
        p["notes"] = (p.get("notes") or []) + ["3 SEP 2026 — C025'S CORE SETTLED: his own birth certificate no. 46323 is in the record at full resolution (media/264): born 9 Nov 1936 at 902 W. Madison St., Kokomo; father Eldo K. Hunter; mother written 'Hazel B. BROUSE' (spelling question now on C025). Still open: the 2017 death certificate image (020936) — not in Ancestry's 2012-2017 index (recent-death privacy window); the paper original remains the route."]
    if p.get("id") == "P0173":
        p["source_ids"] = (p.get("source_ids") or []) + [M266]
    if p.get("ahn") == [11]:
        p["source_ids"] = (p.get("source_ids") or []) + [M265]
        p["notes"] = (p.get("notes") or []) + ["3 SEP 2026: her own 1974 death certificate imaged (media/265): d. 9 Nov 1974, Saint John's Hospital, Alexandria; parents Harry Stephens + Rebecca Birkinbine; informant her son William Mehling; buried St. Joseph's Cemetery, Elwood."]
json.dump(P, io.open(WS + r"\record\persons.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
R.append({"reading_id":"E0220-wlh-1936-cert","image":M264,"image_sha256":SHA264,
 "box_fractional":[0.0,0.0,1.0,1.0],"scale":1,
 "text_read":"Indiana birth certificate no. 46323 (Local 510) — William Lawson Hunter, male, born November 9, 1936 at 902 W. Madison St., Kokomo, Howard Co., IN; father Eldor[?/Eldo] K. Hunter, 36, white, b. Howard Co., potter, 10 years in trade; mother Hazel B. Brouse, 36[?], white, b. Tipton Co., housewife; 9 children born / 9[?] living; physician L. M. [?]; filed ?-13-193[6?]",
 "note":"Controlled read (controls passed) of the tile-stitched full-resolution capture. The mother's surname reads BROUSE — the chart's 'Bouse' and this certificate's 'Brouse' are now both on C025. Index row independently: 9 Nov 1936, Kokomo Howard, parents Eldo K., Hazel B."})
R.append({"reading_id":"E0218-may-1974-cert","image":M265,"image_sha256":SHA265,
 "box_fractional":[0.0,0.0,1.0,1.0],"scale":1,
 "text_read":"Local No. 951 / State No. 74-041227 — May Philomena Mehling, d. Nov 9 1974, Saint John's Hospital, Alexandria, Madison Co. IN; res. 705 W. Madison St.; housewife; b. 1897 Madison Co.; father Harry Stephens, mother Rebecca Birkinbine; informant son William Mehling; buried Nov 11 1974 St. Joseph's Cemetery, Elwood",
 "note":"Controlled read (controls passed)."})
R.append({"reading_id":"E0221-harryN-1983-cert","image":M266,"image_sha256":SHA266,
 "box_fractional":[0.0,0.0,1.0,1.0],"scale":1,
 "text_read":"Harry N. Stephens, d. July 5 1983, Greene County General Hospital, Linton IN, age 83; b. 10 Aug 1899 Indiana; married, wife Ivey Opal (Briggs) Stephens; res. 27 W. North St., Bloomfield; father Harry Stephens, mother Rebecca Ann Burkenbine; informant wife; buried July 9 1983 Prairie Chapel Cemetery, Bloomfield",
 "note":"Controlled read (controls passed; one prior run voided on controls, concordant). Age 83 exact against 10 Aug 1899."})
json.dump(R, io.open(WS + r"\record\readings.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# C025 update
C = json.load(open(WS + r"\record\conflicts.json", encoding="utf-8"))
for c in C:
    if c.get("conflict_id") == "C025":
        c["status"] = "OPEN — LINK NOW IMAGED; SPELLING QUESTION REMAINS"
        c["positions"] = c.get("positions", []) + [
            {"claim":"BROUSE (as written on the 1936 birth certificate)","support":"William Lawson Hunter's own birth certificate no. 46323 (media/264, controlled read 3 Sep 2026): mother 'Hazel B. Brouse, born Tipton County'. The record was made in 1936 with the parents as informants' contemporaneous spelling.","type":"record"}]
        c["evidence"] = c.get("evidence", []) + [M264]
        c["update_3sep"] = ("THE LINK QUESTION IS SETTLED: the Derek->William->Eldo chain now stands on the "
            "imaged 1936 birth certificate (father Eldo K. Hunter, 36, potter, b. Howard Co.). The "
            "BROUSE/BOUSE spelling question remains open as a position: the certificate writes BROUSE; the "
            "chart publishes Bouse from the family's other records. Not resolved — two spellings, one "
            "family, both recorded. The 2017 death certificate (020936) is still without an image: not in "
            "Ancestry's 2012-2017 index (recent-death privacy window); the paper original is the route.")
json.dump(C, io.open(WS + r"\record\conflicts.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("C025 updated")
print("DONE batch 6")
