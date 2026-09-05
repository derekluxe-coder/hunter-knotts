# -*- coding: utf-8 -*-
"""Night shift, 5 Sep 2026 (lane A, Birkinbine line). Register media/322 (Nathaniel Birkinbine's own
1912 Indiana death certificate, full-resolution capture), media/323 + media/324 (1850 census, Jefferson
Twp., Henry Co., Ind., household 42) and media/325 + media/326 (negative-search evidence, Moore newspaper
coverage); add ahn 92 David Birkinbine and ahn 93 Sarah Ann Carr; events E0255-E0266; readings; conflict
C052; negative N040. Record edits ONLY in record/ at the workspace root (rule 25d)."""
import json, os, sys, re
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")

IMG322 = "media/322_Birkinbine_Nathaniel_1912_Indiana_death_certificate.jpg"
IMG323 = "media/323_1850_census_Jefferson_Twp_Henry_IN_p386_full.jpg"
IMG324 = "media/324_1850_census_Jefferson_Twp_Henry_IN_lines1-25_Birkinbine_hh42_detail.jpg"
IMG325 = "media/325_negative_Moore_ChroniclingAmerica_NewAlbany_titles_2issues.jpg"
IMG326 = "media/326_negative_Moore_ChroniclingAmerica_MadisonCo_titles_none.jpg"
W322, H322 = 3959.0, 2919.0
W324, H324 = 934.0, 584.0
def fr322(x0, y0, x1, y1): return [round(x0/W322, 4), round(y0/H322, 4), round(x1/W322, 4), round(y1/H322, 4)]
def fr324(x0, y0, x1, y1): return [round(x0/W324, 4), round(y0/H324, 4), round(x1/W324, 4), round(y1/H324, 4)]

READ_BY_322 = ("Orchestrator read at 1.2x-3x from the full-resolution Ancestry tile capture (3959x2919, 48 tiles, "
               "5 Sep 2026); the two parent-name fields controlled-read blind on full-resolution crops by two readers "
               "each (engine targets m322-father-name-fullres: fable + opus, controls Boone/Madison passed, tier B; "
               "m322-mother-name-fullres: fable passed, opus VOID on the Madison control, SINGLE). A first round on the "
               "1568-px screenshot stitch (m322-father-name, m322-mother-name) was VOID: all three readers failed the "
               "'Farmer' control.")
READ_BY_324 = ("Orchestrator read at 2x from the FamilySearch viewer capture of the sheet (media/324, lines 1-25); "
               "household 42 controlled-read blind by two readers each (engine targets m324-hh42-line5 and "
               "m324-hh42-lines5-7, controls Farmer/Catharine passed in all four runs, tier B each).")
CIT322 = ("Indiana State Board of Health, certificate of death, Nathaniel Birkinbine, Boone Twp., Madison Co., "
          "31 Dec 1912 (book mark '50' at top right; Registered No. blank); Indiana Archives and Records "
          "Administration, Death Certificates 1912, roll 07; Ancestry collection 60716 (Indiana, U.S., Death "
          "Certificates, 1899-2017) record 4990676, image 44494_350163-02103 (image 2104 of 2768); captured at "
          "full resolution 5 Sep 2026.")
CIT1850 = ("1850 U.S. census, Henry County, Indiana, population schedule, Jefferson Township, sheet stamped 386 "
           "(handwritten 771), enumerated 2 Oct 1850, dwelling 42, family 42, David Birkinbine household (lines "
           "5-7); NARA microfilm M432, roll 151; FamilySearch 'United States Census, 1850' (collection 1401638), "
           "DGS 004192455 'Indiana: Henry and Howard Counties', image 438 of 629, ark:/61903/3:1:S3HT-6LV9-WK6; "
           "index entry for Nathaniel ark:/61903/1:1:MHJV-MJM; captured 5 Sep 2026.")
IDENTITY = ("Identity of the deceased as the chart's ahn 46: the 1880 census page (media/227, Pipe Creek Twp., "
            "Madison Co.) has Nathaniel Birkinbine 31, farmer, born Indiana, wife Margaret 24 born North Carolina, "
            "daughter Rebecca A. 4; FamilySearch's 1910 census index (ark:/61903/1:1:MKPV-46G, index only, page "
            "not yet captured) has Nathaniel Birkinbine 62, born Indiana, head, Monroe Twp., Madison Co., wife "
            "Margaret 55 born North Carolina; this certificate has Nathaniel Birkinbine, 64, born 1848 Indiana, "
            "married, Boone Twp., Madison Co., informant Margret Birkinbine; FamilySearch's Indiana Death Index "
            "1882-1920 (ark:/61903/1:1:VZ77-VW7) and Find a Grave index (ark:/61903/1:1:QL7R-29DR, Park View "
            "Cemetery, Alexandria) carry the same death 31 Dec 1912. One man, one wife, one county across "
            "1880-1912; the surname is rare.")

def main():
    # ---- idmap.json: mint the two new chart ids exactly as build.py would (by ahn, in ahn order)
    p = os.path.join(REC, "idmap.json"); idmap = json.load(open(p))
    for a in (92, 93):
        if str(a) not in idmap["by_ahn"]:
            idmap["by_ahn"][str(a)] = f"P{idmap['next']:04d}"; idmap["next"] += 1
    json.dump(idmap, open(p, "w"), indent=1)
    P92, P93 = idmap["by_ahn"]["92"], idmap["by_ahn"]["93"]
    P46, P47 = idmap["by_ahn"]["46"], idmap["by_ahn"]["47"]
    print("ids:", P46, P47, P92, P93)

    # ---- sources.json
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    for i in (IMG322, IMG323, IMG324, IMG325, IMG326):
        assert not any(s.get("id") == i for s in src), i
    src.append({
      "id": IMG322, "image": IMG322, "thumb": "mediacat/322_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (night shift, lane A; full-resolution tile capture, 3959x2919) · NATHANIEL "
                  "BIRKINBINE'S OWN DEATH CERTIFICATE, Indiana State Board of Health, Madison County, Boone Township, book "
                  "mark 50: 'Nathaniel Birkinbine', male, white, married; DATE OF BIRTH 1848 June 22; aged 64 y 6 m 9 d; "
                  "died Dec. 31 1912 at 2 P.M.; cause Neuritis, contributory Myocarditis; attended Aug. 28 to Dec. 23 1912 "
                  "by F. G. He[?]t M.D., Alexandria; BIRTHPLACE OF DECEASED 'Ha[n?]ry Co Ind' (the county word is not "
                  "resolved; Ancestry's indexer read it 'Hungary Co'); NAME OF FATHER 'David Birkinbine' (pencil; two blind "
                  "readers resolved 'David' and left the surname unresolved) born 'Heny Co Ind'; MAIDEN NAME OF MOTHER "
                  "'Sarah Carr' (pencil; the blind reader who passed controls read '[S/L]ara[h] Le[g?]i[s?]'; Ancestry's "
                  "indexer 'Larah Carr') born 'Henry Co'; OCCUPATION Farmer; NAME OF HUSBAND OR WIFE carries 'Nathaniel "
                  "Birkinbine' (the deceased's own name, a clerk's slip); informant Margret Birkinbine, Alexandria; "
                  "PLACE OF BURIAL Parkview, DATE OF BURIAL 'Jan 3 191[2]' (sic), undertaker W. A. Heritage, Alexandria, "
                  "license 1309, embalmed Yes; burial permit E. J. Beardsley; filed Jan 3 1913. Names transcribed AS READ, "
                  "not normalised."),
      "repository": ("Indiana State Board of Health via Ancestry collection 60716, Certificate > 1912 > 07, image 2104 of "
                     "2768, image id 44494_350163-02103, record 4990676; captured through the research browser as 48 "
                     "native tiles, 5 Sep 2026"),
      "citation": CIT322,
      "transcription": ("PLACE OF DEATH County of Madison · Township of Boon Boone · FULL NAME Nathaniel Birkinbine · SEX Male · "
                        "COLOR White · DATE OF BIRTH 1848 (Month) June (Day) 22 · AGE 64 years 6 months 9 days · SINGLE, MARRIED, "
                        "WIDOWED, OR DIVORCED Maried · NAME OF HUSBAND OR WIFE Nathaniel Birkinbine · BIRTHPLACE OF DECEASED "
                        "Ha[n?]ry Co Ind · NAME OF FATHER David Birkinbine · BIRTHPLACE OF FATHER Heny Co Ind · MAIDEN NAME OF "
                        "MOTHER Sarah Carr · BIRTHPLACE OF MOTHER Henry Co · OCCUPATION OF DECEASED Farmer · (Informant) Margret "
                        "Birkinbine · (Address) Alexandria [rest faint] · BURIAL PERMIT ISSUED BY E. J. Beardsley · Filed Jan 3 "
                        "1913 · DATE OF DEATH Dec. 31 1912 · I HEREBY CERTIFY, That I attended deceased from Aug. 28 1912 to "
                        "Dec. 23 1912, that I last saw him alive on Dec. 23 1912, and that death occurred, on the date stated "
                        "above, at 2 P. M. · The CAUSE OF DEATH was as follows: Neuritis 19 · Contributory (SECONDARY) "
                        "Myocarditis · (Signed) F. G. He[?]t M.D., 1/1 1913, (Address) Alexandria · PLACE OF BURIAL OR REMOVAL "
                        "Parkview · DATE OF BURIAL Jan 3 191[2] · UNDERTAKER W. A. Heritage · No. OF LICENSE 1309 · ADDRESS "
                        "Alexandria · WAS THE BODY EMBALMED? Yes · Registered No. [blank] · [50 at top right]"),
      "attached_to": [P46, P47, P92, P93],
      "verified_against_image": ("Controlled engine reads on full-resolution crops, 5 Sep 2026: m322-father-name-fullres "
                                 "(fable 'David B[a/u][r/n]?[k/h]??[t/d]??', opus 'David [surname unresolvable]'; controls "
                                 "Boone/Madison passed, tier B) and m322-mother-name-fullres (fable '[S/L]ara[h][+unresolved "
                                 "strokes] Le[g?]i[s?]', controls passed; opus VOID on the Madison control). Round 1 on the "
                                 "low-resolution stitch VOID (Farmer control failed by all three readers). Typed and ink fields "
                                 "read by the orchestrator at 1.2x-3x; crops registered E0255-E0266."),
    })
    cap1850 = ("CAPTURED 5 Sep 2026 (night shift, lane A; FamilySearch viewer screenshot) · 1850 U.S. CENSUS, Jefferson "
               "Township, Henry County, Indiana, sheet stamped 386 (handwritten 771), 'enumerated by me, on the 2[nd] day "
               "of October 1850, John W. G[?]ubbs Ass't Marshal': line 5 '42 42 David Birkinbine 26 m w Farmer [blank] "
               "Ohio'; line 6 'Sarah Ann [ditto] 23 f w [blank] [blank] Ind'; line 7 'Nathaniel [ditto] 2 m w [blank] "
               "[blank] [ditto = Ind]'; line 8 '43 43 George Hoover 36 m w Farmer 5000 Va'. Lines 1-4 are the tail of "
               "the Swope household above (Jane 8, Emely 6, Benjamin 4, Elizabeth 2; surname from the index).")
    src.append({
      "id": IMG323, "image": IMG323, "thumb": "mediacat/323_t.jpg", "on_server": True,
      "caption": cap1850 + " THIS FILE: the whole sheet at reduced size (434x560), for the header and the line numbers; "
                 "the readable detail is media/324.",
      "repository": ("FamilySearch, United States Census, 1850 (collection 1401638), DGS 004192455 'Indiana: Henry and "
                     "Howard Counties (NARA M432, roll 151)', image 438 of 629, ark:/61903/3:1:S3HT-6LV9-WK6 (viewer "
                     "screenshot, 5 Sep 2026)"),
      "citation": CIT1850,
      "transcription": ("SCHEDULE I. Free Inhabitants in Jefferson Township in the County of Henry State of Indiana "
                        "enumerated by me, on the 2[nd] day of October 1850. John W. G[?]ubbs Ass't Marshal · 386 · [lines "
                        "5-8 as read on media/324:] 42 42 David Birkinbine 26 m w Farmer [blank] Ohio | Sarah Ann [ditto] "
                        "23 f w [blank] [blank] Ind | Nathaniel [ditto] 2 m w [blank] [blank] [ditto] | 43 43 George Hoover "
                        "36 m w Farmer 5000 Va"),
      "attached_to": [P46, P92, P93],
      "verified_against_image": "Header read by the orchestrator at 3x; the household lines are verified on media/324.",
    })
    src.append({
      "id": IMG324, "image": IMG324, "thumb": "mediacat/324_t.jpg", "on_server": True,
      "caption": cap1850 + " THIS FILE: lines 1-25 of the sheet at viewer zoom (934x584). Blind controlled reads: "
                 "m324-hh42-line5 (fable '42 | 42 | David Birkinbine | 26 (second digit 6 or 0) | M | W | Farmer | "
                 "[blank] | Ohio'; opus '42 | 42 | David B-i-r-[k/h]-i-n-b-i-[n/r]-e | 2[0?] | M | W | Farmer | blank | "
                 "Ohio'; tier B) and m324-hh42-lines5-7 (fable and opus, both: Sarah Ann 23 F W Ind / Nathaniel 2 M W "
                 "[ditto] / George Hoover 36 Farmer 5000 Va; tier B; that crop as built began at line 6).",
      "repository": ("FamilySearch, United States Census, 1850 (collection 1401638), DGS 004192455, image 438 of 629, "
                     "ark:/61903/3:1:S3HT-6LV9-WK6 (viewer screenshot at zoom, 5 Sep 2026)"),
      "citation": CIT1850,
      "transcription": ("[line 5] 42 42 David Birkinbine 26 m w Farmer [blank] Ohio · [line 6] Sarah Ann [ditto] 23 f w "
                        "[blank] [blank] Ind · [line 7] Nathaniel [ditto] 2 m w [blank] [blank] [ditto] · [line 8] 43 43 "
                        "George Hoover 36 m w Farmer 5000 Va"),
      "attached_to": [P46, P92, P93],
      "verified_against_image": ("Four blind controlled engine runs (m324-hh42-line5 fable/opus, m324-hh42-lines5-7 "
                                 "fable/opus), every control passed, 5 Sep 2026; orchestrator read at 2x. The age 26: "
                                 "fable '26 (second digit 6 or 0)', opus '2[0?]', orchestrator 26."),
    })
    src.append({
      "id": IMG325, "image": IMG325, "thumb": "mediacat/325_t.jpg", "on_server": True,
      "caption": ("SEARCH EVIDENCE 5 Sep 2026 · Chronicling America (Library of Congress) title list filtered to "
                  "Indiana + city New Albany: two titles only - 'Ohio Valley Worker : Official Paper of the Federated "
                  "Trades Council of Louisville, Trades and Labor Council of New Albany, Central Labor Union of "
                  "Jeffersonville ([Louisville, Ky.]) 1904-????' (one issue) and 'The Weekly Review (New Albany, Ind.) "
                  "1881-188?' (one issue). No New Albany title covers 1875, 1889 or 1922."),
      "repository": "loc.gov, Chronicling America collection search (screenshot, 5 Sep 2026)",
      "citation": ("Library of Congress, Chronicling America, collection search https://www.loc.gov/collections/"
                   "chronicling-america/?fa=location_state:indiana|location_city:new+albany&dl=title, viewed 5 Sep 2026."),
      "transcription": ("Results: 1-2 of 2. Refined by: Part of: Chronicling America; Available Online; State/Province "
                        "(Geographic Coverage): Indiana; City: New Albany. Title: Ohio Valley Worker : Official Paper of the "
                        "Federated Trades Council of Louisville, Trades and Labor Council of New Albany, Central Labor Union "
                        "of Jeffersonville ([Louisville, Ky.]) 1904-???? (1); The Weekly Review (New Albany, Ind.) 1881-188? (1)"),
      "attached_to": [],
      "verified_against_image": "Screenshot of the live search result; the two titles and their counts are printed on it.",
    })
    src.append({
      "id": IMG326, "image": IMG326, "thumb": "mediacat/326_t.jpg", "on_server": True,
      "caption": ("SEARCH EVIDENCE 5 Sep 2026 · Chronicling America (Library of Congress) title list filtered to "
                  "Indiana + county Madison: 'No results found'. No Alexandria, Elwood or Anderson newspaper is "
                  "digitized there; a 1922 death notice for Mattie (Moore) Mehling Ward cannot be searched in this archive."),
      "repository": "loc.gov, Chronicling America collection search (screenshot, 5 Sep 2026)",
      "citation": ("Library of Congress, Chronicling America, collection search https://www.loc.gov/collections/"
                   "chronicling-america/?fa=location_state:indiana|location_county:madison&dl=title, viewed 5 Sep 2026."),
      "transcription": ("No results found. Suggestions: Remove a constraint: Refined by: Part of: Chronicling America; "
                        "Available Online; State/Province (Geographic Coverage): Indiana; County: Madison"),
      "attached_to": [],
      "verified_against_image": "Screenshot of the live search result.",
    })
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: 322-326 registered")

    # ---- persons.json
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    assert not any(x.get("ahn") in ([92], [93]) for x in ps)
    per46 = next(x for x in ps if x.get("ahn") == [46])
    per47 = next(x for x in ps if x.get("ahn") == [47])
    for i in (IMG322, IMG324, IMG323):
        if i not in per46["source_ids"]: per46["source_ids"].append(i)
    if IMG322 not in per47["source_ids"]: per47["source_ids"].append(IMG322)
    per46["life_string"] = "22 Jun 1848 Indiana - 31 Dec 1912 Boone Twp., Madison Co., Ind."
    per46["notes"].append(
        "5 SEP 2026: his own 1912 death certificate imaged at full resolution (media/322): born 22 Jun 1848, died 31 Dec "
        "1912 Boone Twp., Madison Co.; NAME OF FATHER David Birkinbine, MAIDEN NAME OF MOTHER Sarah Carr; informant Margret "
        "Birkinbine. The 1850 census of Jefferson Twp., Henry Co. (media/323, media/324) enumerates him aged 2 with David "
        "26 and Sarah Ann 23. Slots 92 and 93 filled (E0257). Spelling: the chart's Birkenbine is the 1880 census; the "
        "certificate and the 1850 sheet have Birkinbine.")
    per47["notes"].append(
        "5 SEP 2026: 'Margret Birkinbine' of Alexandria is the informant on Nathaniel's 1912 death certificate (media/322); "
        "the paper does not state her relationship. FamilySearch's 1910 census index (ark:/61903/1:1:MKPV-46G, page not "
        "yet captured) has her as his wife, 55, born North Carolina, Monroe Twp.")
    ps.append({"ahn": [92], "name": "David Birkinbine", "living": False,
               "life_string": "b. ~1824 Ohio (aged 26 in 1850)", "life_parsed": None,
               "father_id": None, "mother_id": None, "source_ids": [IMG322, IMG324, IMG323],
               "notes": ["ADDED 5 Sep 2026 (night shift, lane A): NAME OF FATHER on his son Nathaniel's 1912 Indiana death "
                         "certificate (media/322), and head of household 42, Jefferson Twp., Henry Co., Ind., 2 Oct 1850, "
                         "aged 26, farmer, born Ohio, with Sarah Ann 23 and Nathaniel 2 (media/324). Birthplace conflict "
                         "C052: Ohio (1850 sheet) against 'Heny Co Ind' (1912 informant). Routes: the 1860 census of "
                         "Lafayette Twp., Madison Co. (FamilySearch index 'Nathn Burkenbun', ark:/61903/1:1:M4N6-J7G, puts "
                         "the family there); his own death record; his marriage to Sarah Ann Carr, Henry Co., c. 1845-48."],
               "kin_raw": None})
    ps.append({"ahn": [93], "name": "Sarah Ann Carr", "living": False,
               "life_string": "b. ~1827 Indiana (aged 23 in 1850)", "life_parsed": None,
               "father_id": None, "mother_id": None, "source_ids": [IMG322, IMG324, IMG323],
               "notes": ["ADDED 5 Sep 2026 (night shift, lane A): MAIDEN NAME OF MOTHER 'Sarah Carr' on her son Nathaniel's "
                         "1912 death certificate (media/322; pencil: orchestrator's read at 3x; the blind reader who passed "
                         "controls read '[S/L]ara[h] Le[g?]i[s?]'; Ancestry's indexer 'Larah Carr'), and 'Sarah Ann', 23, born "
                         "Indiana, in David Birkinbine's household in 1850 (media/324). The surname Carr rests on the "
                         "certificate alone and is graded PROBABLE (E0266). Routes: the Birkinbine-Carr marriage record, "
                         "Henry Co., Ind., c. 1845-48; the 1860 census of Lafayette Twp., Madison Co."],
               "kin_raw": None})
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 46, 47 updated; 92, 93 added")

    # ---- events.json
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    new_ids = [f"E{n:04d}" for n in range(255, 267)]
    assert not any(e["event_id"] in new_ids for e in ev)
    ev += [
     {"event_id": "E0255", "type": "death", "person_ahn": 46, "person_name": "Nathaniel Birkenbine (Birkinbine on the certificate)",
      "date": "1912-12-31", "date_precision": "day", "place": "Boone Township, Madison County, Indiana",
      "source_ids": [IMG322], "confidence": "CONFIRMED",
      "single_source_reason": "A state death certificate is the primary record of the death.",
      "basis": ("His own certificate: died Dec. 31 1912 at 2 P.M., Boone Township, Madison County; the attending physician "
                "certifies the date and the age at death (64 y 6 m 9 d) is exactly 22 Jun 1848 to 31 Dec 1912, so the date "
                "is secure. " + IDENTITY),
      "quote": ("FULL NAME Nathaniel Birkinbine · County of Madison · Township of Boone · DATE OF DEATH Dec. 31 1912 · death "
                "occurred, on the date stated above, at 2 P. M. · CAUSE OF DEATH Neuritis · Contributory Myocarditis"),
      "read_by": READ_BY_322,
      "note": ("FIRST DOCUMENT OF HIS OWN ON THIS CARD (the card carried only the 1880 household). The chart spells him "
               "Birkenbine (1880 census); this certificate and the 1850 sheet spell Birkinbine.")},
     {"event_id": "E0256", "type": "birth", "person_ahn": 46, "person_name": "Nathaniel Birkenbine",
      "date": "1848-06-22", "date_precision": "day",
      "place": "Indiana (county as written 'Ha[n?]ry Co', not resolved)",
      "source_ids": [IMG322], "confidence": "PROBABLE",
      "basis": ("Date of birth and birthplace as stated on his own death certificate by the informant (Margret Birkinbine); "
                "secondary information on a death record, so PROBABLE. Arithmetic: 22 Jun 1848 to 31 Dec 1912 is 64 years 6 "
                "months 9 days, exactly the age the certificate states. The county word after 'BIRTHPLACE OF DECEASED' is "
                "read 'Ha[n?]ry Co Ind' by the orchestrator; Ancestry's indexer read it 'Hungary Co'; the same hand wrote "
                "'Heny Co Ind' and 'Henry Co' for his parents' birthplaces on the same paper. The 1850 census enumerates him "
                "aged 2 in Henry County (media/324); the county of birth is not asserted from that. 'Ind' is clear."),
      "quote": "DATE OF BIRTH 1848 (Month) June (Day) 22 · AGE 64 years 6 months 9 days · BIRTHPLACE OF DECEASED Ha[n?]ry Co Ind",
      "read_by": READ_BY_322},
     {"event_id": "E0257", "type": "parentage", "person_ahn": 46, "person_name": "Nathaniel Birkenbine (Birkinbine on the certificate)",
      "date": "1912-12-31", "date_precision": "day", "place": "Boone Township, Madison County, Indiana",
      "source_ids": [IMG322, IMG324], "confidence": "CONFIRMED",
      "parents": ["David Birkinbine", "Sarah Ann Carr"],
      "basis": ("His own death certificate names his father and his mother's maiden name (CONFIDENCE_POLICY: a death "
                "certificate naming the deceased's parents confirms the link), and an independent record agrees: the 1850 "
                "census of Jefferson Township, Henry County, Indiana (media/324) enumerates household 42 as David Birkinbine "
                "26, farmer, born Ohio; Sarah Ann 23, born Indiana; Nathaniel 2, born Indiana - a David + Sarah household "
                "with a Nathaniel born about 1848 in Indiana, which is this man's stated birth year and state. THE READINGS. "
                "Certificate, pencil: FATHER read 'David Birkinbine' by the orchestrator at 3x on the full-resolution "
                "capture; two blind readers on the same crop agreed on 'David' and left the surname unresolved (fable "
                "'David B[a/u][r/n]?[k/h]??[t/d]??', opus 'David [surname unresolvable]'); Ancestry's indexer read 'David "
                "Birkinbine'. MOTHER read 'Sarah Carr' by the orchestrator; the one blind reader who passed controls read "
                "'[S/L]ara[h][+unresolved strokes] Le[g?]i[s?]' (the other run was VOID on a control); Ancestry's indexer "
                "read 'Larah Carr'. Census, ink: 'David Birkinbine' read by both blind readers (fable 'David Birkinbine', "
                "opus 'David B-i-r-[k/h]-i-n-b-i-[n/r]-e'); 'Sarah Ann' and 'Nathaniel' read by both. " + IDENTITY +
                " The two persons this link creates are named from the documents: David Birkinbine (given name on both "
                "records; surname resolved on the census, unresolved to blind readers on the pencil certificate) and Sarah "
                "Ann Carr (given names from the census, maiden surname from the certificate alone - PROBABLE as an "
                "attribute, E0266)."),
      "quote": ("FULL NAME Nathaniel Birkinbine · NAME OF FATHER David Birkinbine · BIRTHPLACE OF FATHER Heny Co Ind · MAIDEN "
                "NAME OF MOTHER Sarah Carr · BIRTHPLACE OF MOTHER Henry Co  ||  1850 census, Jefferson Twp., Henry Co., Ind.: "
                "42 42 David Birkinbine 26 m w Farmer [blank] Ohio / Sarah Ann [ditto] 23 f w [blank] [blank] Ind / Nathaniel "
                "[ditto] 2 m w [blank] [blank] [ditto]"),
      "read_by": READ_BY_322 + " " + READ_BY_324,
      "note": ("THE 92 x 93 -> 46 LINK: two new persons on the chart, ahn 92 David Birkinbine and ahn 93 Sarah Ann Carr, "
               "on two independent records (the son's death certificate; the 1850 household). David's birthplace is in "
               "conflict (C052). The 1850 sheet has no relationship column; what it shows is the household, and the "
               "certificate supplies the relationship.")},
     {"event_id": "E0258", "type": "burial", "person_ahn": 46, "person_name": "Nathaniel Birkenbine",
      "date": "1913-01-03", "date_precision": "day",
      "place": "Parkview [cemetery], Alexandria (undertaker's town), Madison County, Indiana",
      "source_ids": [IMG322], "confidence": "PROBABLE",
      "basis": ("Certificate: PLACE OF BURIAL OR REMOVAL 'Parkview', DATE OF BURIAL 'Jan 3' with the year written '191[2]' - "
                "the final digit reads as 2, which cannot be right for a death on 31 Dec 1912; the physician signed 1/1 1913 "
                "and the certificate was filed Jan 3 1913, so the burial is recorded as 3 Jan 1913 and graded PROBABLE "
                "because the year digit on the paper is a slip. Undertaker W. A. Heritage, Alexandria, license 1309; "
                "embalmed 'Yes'. FamilySearch's Find a Grave index (ark:/61903/1:1:QL7R-29DR, index only) names Park View "
                "Cemetery, Alexandria."),
      "quote": ("PLACE OF BURIAL OR REMOVAL Parkview · DATE OF BURIAL Jan 3 191[2] · UNDERTAKER W. A. Heritage · No. OF "
                "LICENSE 1309 · ADDRESS Alexandria · WAS THE BODY EMBALMED? Yes · Filed Jan 3 1913"),
      "read_by": READ_BY_322},
     {"event_id": "E0259", "type": "marital_history", "person_ahn": 46, "person_name": "Nathaniel Birkenbine (Birkinbine on the certificate)",
      "date": "1912-12-31", "date_precision": "day", "place": "Boone Township, Madison County, Indiana",
      "source_ids": [IMG322], "confidence": "CONFIRMED",
      "single_source_reason": "His own certificate states his marital status at death.",
      "basis": ("Certificate: 'Maried'. The NAME OF HUSBAND OR WIFE field carries 'Nathaniel Birkinbine' - the deceased's own "
                "name, in the ink hand: a clerk's slip, so the field does not name the wife. Informant 'Margret Birkinbine', "
                "Alexandria; relationship not stated on the paper. The wife's identity rests on the 1880 census page "
                "(media/227: Margaret, 24, born North Carolina) and FamilySearch's 1910 census index (Margaret, 55, born "
                "North Carolina; index only). This certificate adds only the status 'married' at death."),
      "quote": ("FULL NAME Nathaniel Birkinbine · SINGLE, MARRIED, WIDOWED, OR DIVORCED Maried · NAME OF HUSBAND OR WIFE "
                "Nathaniel Birkinbine · (Informant) Margret Birkinbine · (Address) Alexandria"),
      "read_by": READ_BY_322},
     {"event_id": "E0260", "type": "attribute", "person_ahn": 46, "person_name": "Nathaniel Birkenbine",
      "date": "1912-12-31", "date_precision": "day", "place": "Boone Township, Madison County, Indiana",
      "source_ids": [IMG322], "confidence": "PROBABLE",
      "basis": ("OCCUPATION OF DECEASED: read 'Farmer' by the orchestrator at 3x on the full-resolution capture (a flourished "
                "capital F). As a blind control on the 1568-px stitch the same word was read 'Lardner' by two readers and "
                "'Fa[?]t[?]er' by a third, so it is graded PROBABLE until a reader confirms it at full resolution. The 1880 "
                "census (media/227) has him 'farmer'."),
      "quote": "OCCUPATION OF DECEASED Farmer",
      "read_by": READ_BY_322},
     {"event_id": "E0261", "type": "attribute", "person_ahn": 92, "person_name": "David Birkinbine",
      "date": "1850-10-02", "date_precision": "day", "place": "Jefferson Township, Henry County, Indiana",
      "source_ids": [IMG324, IMG323], "confidence": "CONFIRMED",
      "single_source_reason": "media/323 and media/324 are one census sheet (whole and detail): a single witness, the enumeration itself, which is the record of the household.",
      "basis": ("1850 census, Jefferson Township, Henry County, Indiana, enumerated 2 Oct 1850, dwelling 42, family 42, "
                "line 5: David Birkinbine, 26, male, white, Farmer, no real-estate value, born Ohio; with him Sarah Ann 23 "
                "(born Indiana) and Nathaniel 2 (born Indiana). Identity: this is the David Birkinbine named as father on "
                "Nathaniel's 1912 certificate (E0257) - the household holds a Nathaniel born about 1848 in Indiana with a "
                "Sarah. Read blind by two readers (tier B): fable 'David Birkinbine | 26 (second digit 6 or 0)', opus 'David "
                "B-i-r-[k/h]-i-n-b-i-[n/r]-e | 2[0?]'; the orchestrator reads 26 at 2x."),
      "quote": "42 42 David Birkinbine 26 m w Farmer [blank] Ohio",
      "read_by": READ_BY_324,
      "note": "His birthplace here (Ohio) is contradicted by the 1912 certificate's 'Heny Co Ind' - conflict C052."},
     {"event_id": "E0262", "type": "birth", "person_ahn": 92, "person_name": "David Birkinbine",
      "date": "1824", "date_precision": "year", "place": "Ohio (per the 1850 census; disputed, C052)",
      "source_ids": [IMG324], "confidence": "PROBABLE",
      "basis": ("Age 26 on 2 Oct 1850 puts the birth between Oct 1823 and Oct 1850 less 26 years, i.e. 1823/1824; the year "
                "is recorded as 1824 for the chart and will be refined by his own later record. Birthplace Ohio is the "
                "enumerator's entry; the 1912 certificate's informant said 'Heny Co Ind' (C052)."),
      "quote": "42 42 David Birkinbine 26 m w Farmer [blank] Ohio",
      "read_by": READ_BY_324},
     {"event_id": "E0263", "type": "attribute", "person_ahn": 93, "person_name": "Sarah Ann Carr",
      "date": "1850-10-02", "date_precision": "day", "place": "Jefferson Township, Henry County, Indiana",
      "source_ids": [IMG324, IMG323], "confidence": "CONFIRMED",
      "single_source_reason": "media/323 and media/324 are one census sheet (whole and detail): a single witness, the enumeration itself.",
      "basis": ("1850 census, Jefferson Township, Henry County, Indiana, dwelling 42, family 42, line 6: Sarah Ann [ditto = "
                "Birkinbine], 23, female, white, born Indiana, in David Birkinbine's household with Nathaniel 2. Identity: "
                "the 'Sarah' named as Nathaniel's mother ('Sarah Carr', maiden name) on his 1912 certificate (E0257). Read "
                "blind by two readers (tier B): fable 'Sarah Ann \" 23 F W Ind.', opus 'Sarah Ann [ditto surname] / 23 [2nd "
                "digit 3-or-5] / F / W / Ind'; the orchestrator reads 23 at 2x."),
      "quote": "Sarah Ann [ditto] 23 f w [blank] [blank] Ind",
      "read_by": READ_BY_324},
     {"event_id": "E0264", "type": "birth", "person_ahn": 93, "person_name": "Sarah Ann Carr",
      "date": "1827", "date_precision": "year", "place": "Indiana",
      "source_ids": [IMG324], "confidence": "PROBABLE",
      "basis": ("Age 23 on 2 Oct 1850 puts the birth in 1826/1827; recorded as 1827 for the chart, to be refined by her own "
                "record. Born Indiana per the enumerator; the 1912 certificate's informant said 'Henry Co' (E0266) - the two "
                "agree on the state."),
      "quote": "Sarah Ann [ditto] 23 f w [blank] [blank] Ind",
      "read_by": READ_BY_324},
     {"event_id": "E0265", "type": "attribute", "person_ahn": 92, "person_name": "David Birkinbine",
      "date": "1912-12-31", "date_precision": "day", "place": "Henry County, Indiana (birthplace as stated: 'Heny Co Ind')",
      "source_ids": [IMG322], "confidence": "PROBABLE",
      "basis": ("BIRTHPLACE OF FATHER 'Heny Co Ind' (the r of Henry is not separately formed) on his son Nathaniel's 1912 "
                "death certificate, informant Margret Birkinbine. An informant's statement about the deceased's parent is "
                "secondary: PROBABLE. It contradicts the 1850 census, where the enumerator wrote Ohio (E0261) - conflict C052."),
      "quote": "NAME OF FATHER David Birkinbine · BIRTHPLACE OF FATHER Heny Co Ind",
      "read_by": READ_BY_322},
     {"event_id": "E0266", "type": "attribute", "person_ahn": 93, "person_name": "Sarah Ann Carr",
      "date": "1912-12-31", "date_precision": "day", "place": "Henry County, Indiana (birthplace as stated: 'Henry Co')",
      "source_ids": [IMG322], "confidence": "PROBABLE",
      "basis": ("MAIDEN NAME OF MOTHER 'Sarah Carr' and BIRTHPLACE OF MOTHER 'Henry Co' on her son Nathaniel's 1912 death "
                "certificate, informant Margret Birkinbine; secondary information: PROBABLE. The pencil surname is read "
                "'Carr' by the orchestrator at 3x; the blind reader who passed controls read it 'Le[g?]i[s?]' and the given "
                "name '[S/L]ara[h]'; Ancestry's indexer read 'Larah Carr'. The maiden name Carr therefore rests on the "
                "orchestrator's read and the index, and is carried as PROBABLE until her own record (a marriage record in "
                "Henry County, c. 1845-48) settles it."),
      "quote": "MAIDEN NAME OF MOTHER Sarah Carr · BIRTHPLACE OF MOTHER Henry Co",
      "read_by": READ_BY_322},
    ]
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events: E0255-E0266 written")

    # ---- readings.json (crop coordinates, rule 22)
    crop.record(IMG322, fr322(2300,830,3800,1300), 1.4, "Dec. 31 1912 / attended Aug. 28 1912 to Dec. 23 1912 / last saw him alive Dec. 23 1912", "E0255-deathdate", note="DATE OF DEATH and attendance lines.")
    crop.record(IMG322, fr322(1300,560,3959,800), 1.2, "Nathaniel Birkinbine", "E0255-fullname", note="FULL NAME field, ink.")
    crop.record(IMG322, fr322(980,900,2300,1300), 1.5, "1848 / June / 22 / 64 years 6 months 9 days", "E0256-dob", note="DATE OF BIRTH and AGE fields; the year 1848 is written left of the (Month) label.")
    crop.record(IMG322, fr322(1230,1540,2000,1690), 3, "Ha[n?]ry Co Ind", "E0256-bpdeceased", note="BIRTHPLACE OF DECEASED, pencil; county word not resolved (Ancestry index: 'Hungary Co').")
    crop.record(IMG322, fr322(1230,1670,2220,1810), 3, "David Birkinbine [orchestrator; blind: fable 'David B[a/u][r/n]?[k/h]??[t/d]??', opus 'David [surname unresolvable]']", "E0257-father",
                note="NAME OF FATHER, pencil. Engine target m322-father-name-fullres, two blind readers, controls passed, tier B; surname unresolved to both.")
    crop.record(IMG322, fr322(1250,1925,2050,2045), 3, "Sarah Carr [orchestrator; blind: fable '[S/L]ara[h][+unresolved strokes] Le[g?]i[s?]'; opus VOID]", "E0257-mother",
                note="MAIDEN NAME OF MOTHER, pencil. Engine target m322-mother-name-fullres; fable passed controls (SINGLE), opus VOID on the Madison control.")
    crop.record(IMG324, fr324(0,86,934,190), 2, "42 42 David Birkinbine 26 m w Farmer [blank] Ohio / Sarah Ann [ditto] 23 f w [blank] [blank] Ind / Nathaniel [ditto] 2 m w [blank] [blank] [ditto] / 43 43 George Hoover 36 m w Farmer 5000 Va", "E0257-census",
                note="Lines 5-8 of the 1850 sheet; engine targets m324-hh42-line5 and m324-hh42-lines5-7, four runs, all controls passed.")
    crop.record(IMG322, fr322(2300,2270,3800,2760), 1.4, "Parkview / Jan 3 191[2] / W. A. Heritage / 1309 / Alexandria / Yes", "E0258-burial", note="Burial block; the burial year's last digit reads 2 (sic).")
    crop.record(IMG322, fr322(980,1280,2300,1560), 1.5, "Maried / Nathaniel Birkinbine", "E0259-marital", note="Marital status and NAME OF HUSBAND OR WIFE (carries the deceased's own name).")
    crop.record(IMG322, fr322(980,2290,2300,2520), 2, "Margret Birkinbine / Alexandria [rest faint]", "E0259-informant", note="Informant and address.")
    crop.record(IMG322, fr322(1230,2170,2000,2290), 3, "Farmer", "E0260-occupation", note="OCCUPATION OF DECEASED; the word failed as a blind control on the low-resolution stitch.")
    crop.record(IMG324, fr324(0,86,934,136), 2, "42 42 David Birkinbine 26 m w Farmer [blank] Ohio", "E0261-line5", note="Line 5; engine target m324-hh42-line5 (fable, opus), tier B.")
    crop.record(IMG324, fr324(0,124,934,190), 2, "Sarah Ann [ditto] 23 f w [blank] [blank] Ind / Nathaniel [ditto] 2 m w [blank] [blank] [ditto] / 43 43 George Hoover 36 m w Farmer 5000 Va", "E0263-lines6-8", note="Lines 6-8; engine target m324-hh42-lines5-7 (fable, opus), tier B.")
    crop.record(IMG322, fr322(1230,1800,2000,1930), 3, "Heny Co Ind", "E0265-bpfather", note="BIRTHPLACE OF FATHER, pencil, faint.")
    crop.record(IMG322, fr322(1230,2040,2000,2170), 3, "Henry Co", "E0266-bpmother", note="BIRTHPLACE OF MOTHER, pencil.")
    print("readings: 15 crops registered")

    # ---- conflicts.json: David Birkinbine's birthplace
    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    nums = [int(c["conflict_id"][1:]) for c in cf if re.fullmatch(r"C\d+", c.get("conflict_id") or "")]
    cid = f"C{max(nums)+1:03d}"
    cf.append({
      "conflict_id": cid, "status": "OPEN", "severity": "low", "subject_ahn": 92, "subject_name": "David Birkinbine",
      "question": "Where was David Birkinbine born - Ohio or Henry County, Indiana?",
      "positions": [
        {"claim": "Ohio", "support": "1850 census, Jefferson Twp., Henry Co., Ind. (media/324), line 5: David Birkinbine 26 ... Ohio. The enumerator's entry for his own household, in his lifetime.", "type": "record (census enumeration)"},
        {"claim": "Henry County, Indiana", "support": "His son Nathaniel's 1912 Indiana death certificate (media/322), BIRTHPLACE OF FATHER 'Heny Co Ind'; informant Margret Birkinbine, 62 years after the census.", "type": "record (informant statement)"}],
      "evidence": [IMG324, IMG322],
      "note": "The census entry is contemporaneous and about his own household; the certificate's statement is a daughter-in-law's recollection. Recorded rather than smoothed: the chart carries Ohio with the grade PROBABLE (E0262) and the conflict mark.",
      "resolves_if": "His own later enumeration (1860 Lafayette Twp., Madison Co., where FamilySearch's index places the family; 1870; 1880) giving his birthplace; his own death record; or his marriage record. Two of his own records agreeing would settle it.",
      "opened": "2026-09-05"})
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts:", cid, "opened")

    # ---- negatives.json: the Moore newspaper coverage gap (lane B, 5 Sep 2026)
    p = os.path.join(REC, "negatives.json"); ng = json.load(open(p, encoding="utf-8"))
    nums = [int(n["negative_id"][1:]) for n in ng if re.fullmatch(r"N\d+", str(n.get("negative_id") or ""))]
    nid = f"N{max(nums)+1:03d}"
    ng.append({
      "negative_id": nid, "date": "2026-09-05",
      "searched_for": ("Newspaper notices for James W. Moore (ahn 42, d. 1875 New Albany per the legacy card), Harriet "
                       "(Barnaby) Moore (ahn 43, d. 1889) and Mattie (Moore) Mehling Ward (ahn 21, d. 13 Dec 1922 Alexandria) "
                       "in the two free archives, Hoosier State Chronicles (HSC) and Chronicling America (CA)."),
      "where": ("Lane B subagent, 5 Sep 2026, every query enumerated. HSC (Veridian; multi-word queries are AND at sheet "
                "level; control: Moore 1920-25 = 17,869 hits, Mehling 1920-25 = 2, Moore Mehling 1920-25 = 0). Queries "
                "and counts: \"James W. Moore\" 1874-77 = 0; \"James W. Moore\" 1870-80 = 6 (Vigo/Marshall Co. land and local "
                "items, each read, none ours); \"Jas. W. Moore\" 1870-80 = 2 (Terre Haute, not ours); \"Jas. W. Moore\" all "
                "years = 3; \"estate of James W. Moore\" all = 0; \"estate of Jas. W. Moore\" all = 0; Moore \"New Albany\" 1875 "
                "= 40 (all 40 snippets read, no Moore death or estate notice); Moore \"New Albany\" 1874-77 = 276 (not "
                "individually swept); Moore \"New Albany\" 1889 = 478 (first 33 snippets read only); \"Harriet Moore\" "
                "1888-90 = 1 (Indiana Tribuene, Indianapolis, 6 Nov 1888, p. 4, a German real-estate transfer list, not "
                "ours); \"Harriet Moore\" all = 106; \"Mrs. Harriet Moore\" all = 12 (none Indiana in window); \"Harriet "
                "Barnaby\" all = 0; \"Harriet Barnabee\" all = 0; Barnaby 1885-92 = 458 (the 1891 Denver Barnaby trial and "
                "Barnaby Rudge); Moore Barnaby 1840-70 = 16 (read; no marriage); \"Mattie Moore\" all = 240 (Jasper Co. "
                "schoolgirls; none New Albany); \"Mattie Mehling\" all = 0 and 1920-25 = 0; \"Mrs. Mattie Mehling\" all = 0; "
                "\"Martha Mehling\" all = 0; \"M. G. Mehling\" all = 0; Mehling 1922-23 = 0; Mehling 1920-25 = 2 (neither "
                "1922-23); Mehling all = 69 (other counties); \"Michael Mehling\" all = 1 (Indianapolis Times 25 Jan 1945, "
                "unrelated); \"Mattie Moore\" Mehling all = 0; Moore Mehling 1920-25 = 0. CA (loc.gov JSON API; single-word "
                "queries fuzzy-match even in quotes, so every raw count was checked against the sheet's own OCR text): "
                "\"James W. Moore\" Indiana 1875 = 0; Indiana 1874-77 = 1 raw, 0 verified (Indiana State Sentinel 26 May "
                "1874, string absent from all eight sides); Kentucky 1875 = 0; Kentucky 1874-77 = 3 raw, 0 verified (James "
                "Z. Moore, a letter list, James A. Moore); \"Jas. W. Moore\" Indiana 1874-77 = 0; Kentucky 1874-77 = 1 raw, "
                "0 verified; \"James W. Moore\" and \"Jas. W. Moore\" in the Weekly Courier-Journal 1874-77 = 0; \"estate of "
                "James W. Moore\" Indiana and Kentucky 1875-82 = 0; \"Mrs. James W. Moore\" 1870-95 = 115 raw, 0 of 12 checked "
                "(Wis., Ill., Tenn., Neb.); \"widow of James W. Moore\" all = 55 raw, 0 of 12 checked; \"Harriet Moore\" "
                "Indiana 1888-90 = 0; Kentucky 1888-90 = 0; Weekly Courier-Journal 1888-90 = 0; no state 1889 = 1 (The "
                "Appeal, St. Paul, 20 Jul 1889, p. 1: 'Mrs. Harriet Moore mother of Mrs. Terrell ... has gone to Omaha', a "
                "living woman, not ours); \"Harriet Moore\" 1885-95 = 115 raw, 15 checked, all other women; \"Harriet "
                "Barnaby\" Weekly Courier-Journal all = 0; no state all = 1 raw, 0 verified (NY Herald 9 Mar 1865, string "
                "absent); Barnaby Weekly Courier-Journal 1874-77 = 0 and 1888-90 = 6 (Barnaby Rudge advertisements, a "
                "railroad case, a Rhode Island politician); \"Moore\" \"Barnaby\" Indiana 1845-70 = 6 (read; no marriage); "
                "\"Mattie Mehling\" all = 1 raw, 0 verified; \"Martha Mehling\" all = 8 raw, 3 verified other women; "
                "\"Mrs. Michael Mehling\" all = 2 (W.Va., Mo.); \"Mehling\" Indiana 1922-23 = 10 raw, 0 verified (string "
                "absent from all ten); \"Mehling\" Indiana 1 Nov 1922 - 31 Mar 1923 = 0; \"Mehling\", \"Mattie Mehling\", "
                "\"Michael Mehling\", \"Mrs. Michael Mehling\" in the Indianapolis Times 1 Dec 1922 - 31 Jan 1923 = 0 each "
                "(26 digitized issues in Dec 1922, so that window is covered and empty); \"New Albany\" Weekly "
                "Courier-Journal 1875 = 4 (each read, no Moore), 1889 = 11 (each read; one Moore in a political convention "
                "report, 14 Jan 1889, p. 6). COVERAGE, checked against the archives' own title lists: HSC holds five New "
                "Albany titles, none later than 17 Nov 1858 (Indiana Recorder and Public Advertiser 1825-27; Microscope "
                "and General Advertiser 1824; New-Albany Chronicle 1821; The Cresset 1828; The New Albany Daily Ledger 22 "
                "Oct - 17 Nov 1858) and no Madison County title; CA holds two New Albany-tagged titles, The Weekly Review "
                "(one issue, 16 Apr 1881, read in full, two unrelated Moores, no Barnaby) and the Ohio Valley Worker (a "
                "Louisville labor sheet, 1904 onward, one issue), and no Madison County title (media/325, media/326)."),
      "result": ("NOT FOUND, and the reason is a coverage gap, not an absence: no New Albany newspaper for 1875 or 1889 and "
                 "no Alexandria, Elwood or Anderson newspaper for 1922 is digitized in either free archive. Every same-name "
                 "hit was read and each states a different person or place. The New Albany Ledger-Standard was publishing "
                 "in 1875 (quoted second-hand in the Indiana State Sentinel of 15 Dec 1875) and is held by HSC only for 22 "
                 "Oct - 17 Nov 1858."),
      "next": ("The un-digitized runs: New Albany Ledger / Ledger-Standard 1875 and 1889 (Indiana State Library microfilm; "
               "New Albany-Floyd County Public Library), and the Alexandria Times-Tribune or Anderson Herald for December "
               "1922 (Madison County; Newspapers.com via Ancestry). Mattie's own certificate (media/321) already fixes her "
               "death; the newspaper route is for her parents' deaths and the Moore-Barnaby marriage."),
      "source_ids": [IMG325, IMG326],
      "note": ("Hit files kept for the record, none of them our people: laneB/moore/ HSC_IndianaTribune_Indianapolis_"
               "1888-11-06_p4 (Harriet Moore, real estate), CA_TheAppeal_StPaul_1889-07-20_p1 (Harriet Moore, Omaha), "
               "CA_WeeklyCourierJournal_1889-06-24_p8 (the marriages-deaths column that names New Albany people; no "
               "Moore), CA_WeeklyReview_NewAlbany_1881-04-16_p1 (the only digitized New Albany issue).")})
    json.dump(ng, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("negatives:", nid, "logged")

if __name__ == "__main__":
    main()
