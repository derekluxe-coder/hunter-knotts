# -*- coding: utf-8 -*-
"""3 Sep morning, batch 4: the Brunton master key.
- media/262: Gilbert A. Brunton's OWN 1921 death certificate (stitched from
  Ancestry tile API, level 11, full resolution) — names father NOAH BRUNTON
  and mother LOUISA BENTLY -> fills chart slots 52/53 (62-slot unlock).
- media/263: Evaline Louise Knotts' 1989 death certificate (canvas extract)
  — names father Gilbert Brunton, mother Larma Hutson (documents E0091).
- New people: Noah Brunton (ahn 52), Louisa Bently (ahn 53).
- New events E0214-E0217 (death/burial/birth/parentage of ahn 26).
- C047: the 1921 cert's wife field reads 'Louisa' vs Larma elsewhere.
- Readings + ledger override."""
import json, io, hashlib, os, shutil
from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
M262 = "media/262_Brunton_Gilbert_A_1921_Indiana_death_certificate.jpg"
M263 = "media/263_Knotts_Evaline_Louise_Brunton_1989_Indiana_death_certificate.jpg"
G26, L27, EV13 = "I37EA66D626", "I6FD602F351", "I0C6E658D1A"
NOAH_ID, LOUISA_ID = "I52NOAHBR01", "I53LOUIBEN02"  # replaced below with hash-style ids

# stable hex-style ids like the rest of the file
NOAH_ID = "I" + hashlib.sha256(b"noah-brunton-52").hexdigest()[:10].upper()
LOUISA_ID = "I" + hashlib.sha256(b"louisa-bently-53").hexdigest()[:10].upper()

# ---------- media ----------
for src, name in [(os.path.join(WS,"scratch","ancestry_brunton1921_cert_full.jpg"),
                   "262_Brunton_Gilbert_A_1921_Indiana_death_certificate.jpg"),
                  (os.path.join(WS,"scratch","ancestry_brunton_cert_full.jpg"),
                   "263_Knotts_Evaline_Louise_Brunton_1989_Indiana_death_certificate.jpg")]:
    dst = os.path.join(WS, "snap", "main", "media", name)
    im = Image.open(src).convert("RGB")
    im.save(dst, quality=95)
    im.thumbnail((400,400))
    im.convert("RGB").save(os.path.join(WS,"snap","main","mediacat", name.split("_")[0]+"_t.jpg"), quality=82)
print("media 262/263 written")

def sha16(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()[:16]
SHA262 = sha16(os.path.join(WS,"snap","main","media", os.path.basename(M262)))
SHA263 = sha16(os.path.join(WS,"snap","main","media", os.path.basename(M263)))

# ---------- sources ----------
S = json.load(open(os.path.join(WS,"record","sources.json"), encoding="utf-8"))
S.append(dict(id=M262, image=M262, thumb="mediacat/262_t.jpg", on_server=True,
 caption=("THE BRUNTON MASTER KEY — READ 3 Sep (controlled engine read, controls passed) &#183; "
   "GILBERT A. BRUNTON&#8217;S OWN DEATH CERTIFICATE: died 12 September 1921 at 1 P.M., Harrison "
   "Township, Delaware County, Indiana, of pulmonary tuberculosis (2 yrs); born 10 June 1868 in "
   "Indiana; age 53y 3m 2d (arithmetically exact); farmer; wife Louisa Brunton [see conflict C047]; "
   "&#8220;father NOAH BRUNTON (b. Ind.) &#183; mother LOUISA BENTLY (b. Ohio)&#8221;; informant Ray "
   "Brunton of Yorktown, Ind. (his son); buried 14 September 1921, Jones Cemetery, by undertaker "
   "C. C. Davis of Alexandria. The parents&#8217; names fill chart slots 52/53 and unlock the "
   "62-slot block beneath Gilbert."),
 repository="Indiana State Board of Health, Death Certificates, 1900-2017, microfilm; Indiana Archives and Records Administration, via Ancestry collection 60716 (Indiana, U.S., Death Certificates, 1899-2017), roll 44494_350183, image 01525",
 citation=("Indiana death certificate, Gilbert A. Brunton, 12 Sept 1921, Harrison Twp., Delaware Co.; "
   "Ancestry collection 60716 record 5000339, image 44494_350183-01525; captured at full resolution "
   "(tile-stitched) and read through the controlled engine, 3 Sep 2026."),
 transcription=("Name Gilbert A. Brunton | death 12 Sept 1921, 1 P.M., Harrison Twp., Delaware Co., Ind., "
   "pulmonary tuberculosis 2 yrs | born 10 June 1868 Ind., age 53y 3m 2d, farmer | wife Louisa Brunton | "
   "father Noah Brunton b. Ind.[?] | mother Louisa Bently[?] b. Ohio | informant Ray Brunton, Yorktown Ind. | "
   "buried 14 Sept 1921 Jones Cemetery, undertaker C. C. Davis, Alexandria, embalmer lic. 34 | "
   "physician L. H. Mobley[?] M.D."),
 attached_to=[G26, NOAH_ID, LOUISA_ID],
 verified_against_image="Controlled engine read c050a (controls passed) + Ancestry index row 5000339 (dates/place/relatives Noah, Louisa, Levia)."))
S.append(dict(id=M263, image=M263, thumb="mediacat/263_t.jpg", on_server=True,
 caption=("READ 3 Sep (controlled engine read, controls passed) &#183; EVALINE LOUISE KNOTTS&#8217; OWN "
   "DEATH CERTIFICATE (Indiana State No. 89-004158): died 25 February 1989, born 21 September 1907 "
   "Delaware County, Indiana; widowed, housewife, resident of Gaston, Indiana (RR1); &#8220;father "
   "GILBERT BRUNTON, mother LARMA[?] HUTSON&#8221;; informant Duane Knotts (son) of RR1 Alexandria; "
   "buried 28 February 1989, Gardens of Memory, Muncie. A primary document for the Gilbert &#215; "
   "Larma &#8594; Evaline parentage (E0091) and for her death (E0093). Birth 21 Sep 1907 fits the 1910 "
   "census age of 2 (April 1910) exactly."),
 repository="Indiana State Board of Health, via Ancestry collection 60716, roll 44494_351835, image 01682",
 citation=("Indiana death certificate, Evaline Louise Knotts, 25 Feb 1989, Delaware Co.; Ancestry "
   "collection 60716 record 602840350, image 44494_351835-01682; canvas-extracted and read through "
   "the controlled engine, 3 Sep 2026."),
 transcription=("State No. 89-004158 | Evaline Louise KNOTTS, F | d. Feb 25 1989 | b. Sep 21 1907 "
   "Delaware Co. IN | widowed housewife, res. Gaston IN RR1 | father Gilbert Brunton | mother Larma[?] "
   "Hutson | informant Duane Knotts (son) RR1 Alexandria IN 46001 | burial Feb 28 1989 Gardens of "
   "Memory, Muncie IN | Richman Funeral Homes, Gaston IN | cause: respiratory failure due to chronic "
   "obstructive lung disease[?] | certifier Thomas Gibson, Muncie IN."),
 attached_to=[EV13, G26, L27],
 verified_against_image="Controlled engine read c050 (controls passed)."))
json.dump(S, io.open(os.path.join(WS,"record","sources.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))

# ---------- events ----------
E = json.load(open(os.path.join(WS,"record","events.json"), encoding="utf-8"))
byid = {e.get("event_id"): e for e in E}
E.append(dict(event_id="E0214", type="death", person_ahn=26, person_name="Gilbert A. Brunton",
 date="1921-09-12", date_precision="day", place="Harrison Township, Delaware County, Indiana",
 source_ids=[M262], confidence="CONFIRMED", reading_id="E0214-brunton-1921-cert",
 single_source_reason=None,
 basis=("His own death certificate, captured at full resolution and read through the controlled engine "
   "(controls passed, 3 Sep 2026), corroborated by the Ancestry index row (12 Sep 1921, Delaware County). "
   "Age 53y 3m 2d is arithmetically exact against birth 10 June 1868."),
 quote="Gilbert A. Brunton ... 12th day of Sept 1921 ... pulmonary tuberculosis ... age 53y 3m 2d",
 note=("FIRST DOCUMENT FOR HIS DEATH AND THE MASTER KEY FOR HIS PARENTS (father Noah Brunton, mother "
   "Louisa Bently — see E0217). The certificate's wife field reads 'Louisa Brunton' where every other "
   "record names Larma — recorded as conflict C047, not resolved here. Informant was his son Ray."),
 read_by="controlled engine read c050a — full-resolution tile-stitched certificate at 1x, controls passed, 3 Sep 2026; Ancestry index row corroborates"))
E.append(dict(event_id="E0215", type="burial", person_ahn=26, person_name="Gilbert A. Brunton",
 date="1921-09-14", date_precision="day", place="Jones Cemetery, Delaware County, Indiana",
 source_ids=[M262], confidence="CONFIRMED", reading_id="E0214-brunton-1921-cert",
 basis=("The certificate's burial field: buried 14 September 1921, Jones Cemetery, undertaker C. C. Davis of Alexandria."),
 quote="buried 14 Sept 1921 at Jones Cemetery by undertaker C. C. Davis of Alexandria",
 note=None, read_by="controlled engine read c050a, controls passed, 3 Sep 2026"))
E.append(dict(event_id="E0216", type="birth", person_ahn=26, person_name="Gilbert A. Brunton",
 date="1868-06-10", date_precision="day", place="Indiana",
 source_ids=[M262], confidence="CONFIRMED", reading_id="E0214-brunton-1921-cert",
 basis=("The certificate's birth fields: born 10 June 1868 in Indiana; the age field (53y 3m 2d at death 12 Sep 1921) checks exactly. Replaces the estimate '~1867'."),
 quote="b. 10 June 1868 in Ind., age 53y 3m 2d",
 note="EXACT BIRTH DATE REPLACES THE ~1867 ESTIMATE; arithmetic exact.", read_by="controlled engine read c050a, controls passed, 3 Sep 2026"))
E.append(dict(event_id="E0217", type="parentage", person_ahn=26, person_name="Gilbert A. Brunton",
 date="1921-09-12", date_precision="day", place=None,
 source_ids=[M262], confidence="CONFIRMED", reading_id="E0214-brunton-1921-cert",
 basis=("His own death certificate names his parents in full: father Noah Brunton (born Indiana), mother Louisa Bently (born Ohio). A certificate naming the deceased's parents is the CONFIRMED grade under CONFIDENCE_POLICY.md — this is the document that fills chart slots 52 and 53."),
 quote="father Noah Brunton (b. Ind.) · mother Louisa Bently (b. Ohio)",
 note="THE 62-SLOT UNLOCK: Noah Brunton (ahn 52) and Louisa Bently (ahn 53) added as CONFIRMED parents; slots 52-53, 104-107, 208-215, 416-431, 832-863 become reachable.",
 read_by="controlled engine read c050a, controls passed, 3 Sep 2026"))
# enrich E0091 + E0093 with the 1989 certificate
byid["E0091"]["source_ids"].append(M263)
byid["E0091"]["note"] = str(byid["E0091"].get("note") or "") + (" ⚠ 3 SEP 2026: her OWN 1989 death certificate now names the parents directly — 'father Gilbert Brunton, mother Larma[?] Hutson' (media/263) — a third, primary source beside the marriage and census.")
byid["E0093"]["source_ids"].append(M263)
byid["E0093"]["quote"] = "d. Feb 25 1989 ... b. Sep 21 1907 Delaware Co. IN ... father Gilbert Brunton, mother Larma[?] Hutson ... burial Feb 28 1989 Gardens of Memory, Muncie"
byid["E0093"]["read_by"] = "controlled engine read c050 (her 1989 certificate, canvas extract), controls passed, 3 Sep 2026; corroborates the Find a Grave index date"
byid["E0093"]["note"] = str(byid["E0093"].get("note") or "") + (" ⚠ 3 SEP 2026: the certificate adds birth date 21 Sep 1907 (Delaware Co IN), residence Gaston, burial Gardens of Memory Muncie 28 Feb 1989, informant her son Duane Knotts. Quote set from the controlled read of the certificate image.")
json.dump(E, io.open(os.path.join(WS,"record","events.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

# ---------- persons ----------
P = json.load(open(os.path.join(WS,"record","persons.json"), encoding="utf-8"))
for p in P:
    if p.get("ahn") == [26]:
        p["father_id"] = NOAH_ID; p["mother_id"] = LOUISA_ID
        p["source_ids"] = (p.get("source_ids") or []) + [M262, M263]
        p["life_string"] = "10 Jun 1868 – 12 Sep 1921"
    if p.get("ahn") == [13]:
        p["source_ids"] = (p.get("source_ids") or []) + [M263]
        p["life_string"] = "21 Sep 1907 – 25 Feb 1989"
P.append({"id": NOAH_ID, "ahn": [52], "name": "Noah Brunton", "living": False,
 "life_string": "b. Indiana", "life_parsed": None, "father_id": None, "mother_id": None,
 "confidence": "CONFIRMED",
 "source_ids": [M262],
 "notes": ["NAMED AS FATHER on his son Gilbert A. Brunton's own death certificate of 12 Sept 1921 (media/262): 'father Noah Brunton (b. Ind.)'. Slot 52 filled; the 62-slot block beneath Gilbert is now reachable. Nothing else is known about him yet — his own records (census 1850-1880, possible Civil War service) are the next hunt."]})
P.append({"id": LOUISA_ID, "ahn": [53], "name": "Louisa Bently", "living": False,
 "life_string": "b. Ohio", "life_parsed": None, "father_id": None, "mother_id": None,
 "confidence": "CONFIRMED",
 "source_ids": [M262],
 "notes": ["NAMED AS MOTHER on her son Gilbert A. Brunton's own death certificate of 12 Sept 1921 (media/262): 'mother Louisa Bently (b. Ohio)' — the maiden-name field. Slot 53 filled. Surname read 'Bently[?]' with one uncertain stroke; corroborating records (her own death or the 1900 census) should confirm the spelling."]})
json.dump(P, io.open(os.path.join(WS,"record","persons.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

# ---------- readings ----------
R = json.load(open(os.path.join(WS,"record","readings.json"), encoding="utf-8"))
R.append({"reading_id":"E0214-brunton-1921-cert","image":M262,"image_sha256":SHA262,
 "box_fractional":[0.0,0.0,1.0,1.0],"scale":1,
 "text_read":"Gilbert A. Brunton, d. 12 Sept 1921, 1 P.M., Harrison Twp., Delaware Co., Ind., pulmonary tuberculosis (2 yrs); b. 10 June 1868 Ind., age 53y 3m 2d; farmer; wife Louisa Brunton; father Noah Brunton (b. Ind.[?]); mother Louisa Bently[?] (b. Ohio); informant Ray Brunton of Yorktown, Ind.; buried 14 Sept 1921, Jones Cemetery, undertaker C. C. Davis of Alexandria",
 "note":"Controlled read (controls passed) of the tile-stitched full-resolution capture. An earlier run of the same image voided on controls and read the same fields concordantly. 'Bently[?]' and the father's birthplace carry single uncertain strokes; the Ancestry index row independently gives the relatives as Noah, Louisa, Levia."})
R.append({"reading_id":"E0093-evaline-1989-cert","image":M263,"image_sha256":SHA263,
 "box_fractional":[0.0,0.0,1.0,1.0],"scale":1,
 "text_read":"State No. 89-004158 — Evaline Louise KNOTTS, F, d. Feb 25 1989, b. Sep 21 1907 Delaware Co. IN; father Gilbert Brunton, mother Larma[?] Hutson; informant Duane Knotts (son); burial Feb 28 1989 Gardens of Memory, Muncie IN",
 "note":"Controlled read (controls passed) of the canvas extraction."})
json.dump(R, io.open(os.path.join(WS,"record","readings.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))

# ---------- conflict C047 ----------
C = json.load(open(os.path.join(WS,"record","conflicts.json"), encoding="utf-8"))
C.append({"conflict_id":"C047","status":"OPEN","severity":"medium",
 "subject_ahn":27,"subject_name":"Larma Hutson (wife of Gilbert A. Brunton)",
 "question":"Is Gilbert Brunton's wife LARMA Hutson (as every other record says) or LOUISA (as his 1921 death certificate's wife field appears to read)?",
 "positions":[
  {"claim":"Larma","support":"The 1910 census (Larma J., media/230); Evaline's 1989 death certificate naming 'mother Larma[?] Hutson' (media/263); the Ancestry index of Ray F. Bronton's certificate giving mother Larma.","type":"record"},
  {"claim":"Louisa","support":"Gilbert's own 1921 certificate's wife field, read 'wife Louisa Brunton' in two engine reads (one voided on controls, one valid) — media/262.","type":"record"}],
 "evidence":[M262,M263,"media/230_1910_census_Harrison_Twp_Delaware_IN_Gilbert_Brunton_household.jpg"],
 "note":"Two documents on the same family disagree — or the 1921 hand misread/miswrote. Note the certificate ALSO names his mother Louisa (Bently): a clerk or informant slip between wife and mother columns is plausible. NOT resolved here.",
 "resolves_if":"A magnified letter-read of the wife field on media/262, and/or Ray F. Bronton's death certificate (Ancestry 60716 record 602192665) naming his mother, settle it.",
 "opened":"2026-09-03"})
json.dump(C, io.open(os.path.join(WS,"record","conflicts.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("conflicts:", len(C))

# ---------- ledger override ----------
L = json.load(open(os.path.join(WS,"record","verification_ledger.json"), encoding="utf-8"))
L.setdefault("audit_overrides", {})
L["audit_overrides"]["E0091"] = {"status":"verified_two_ways","by":"c050 (Evaline 1989 certificate)","note":"parentage now on marriage + census + her own death certificate (three sources)"}
json.dump(L, io.open(os.path.join(WS,"record","verification_ledger.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("override added; DONE batch 4")
