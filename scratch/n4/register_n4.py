# -*- coding: utf-8 -*-
"""7 Sep 2026 night run, batch N4 - the KILGORE line (Derek's direct maternal line).

Routes RT0014 (1910 census) and RT0015 (1908 birth certificate) were written 07:24:18 ET,
BEFORE the captures (07:27:21 and 07:28:08), through the research browser at native tile
resolution (check P).

  360  Indiana birth certificate no. 27970, Frederick Earle Kilgore, b. 14 Feb 1908,
       Alexandria, Monroe Twp, Madison Co. - the PARENTS lines             route RT0015
  361  1910 U.S. census, Alexandria Ward 3, Madison Co., Ind., E.D. 0114, sheet 9A,
       lines 36-41, West Washington St: the Elmer Kilgore household        route RT0014

WHY IT MATTERS: ahn 28 (Elmer L. Kilgore) and ahn 29 (Hazel M. Walker) had NO document of
any kind - both were family prose. ahn 14 (Fred Kilgore) likewise. These two documents name
all three and state the relationship for Fred himself.

READINGS (check Q - every handwritten word below carries two strong readers on the ledger):
  bc1908-father-name     DISPUTED  opus 'El[n|u]er L. Kilgore' / fable 'Elmer L. Kilyare'
  bc1908-father-bplace   AGREED    'Tipton Co Ind.'
  bc1908-mother-maiden   AGREED    'Hazel Walker'
  bc1908-mother-bplace   ONE READER ONLY - opus VOID on a clipped control crop; NOT registered
                                    as a reading, carried as an owed re-ask
  cen1910-head-name      given name 'Elmer' AGREED by both; surname disputed
                                    (opus 'Hilg??r', fable 'Kilgor')
  cen1910-fredrick-relation AGREED 'Son'
Fields with no blind read (the ages, occupations, residences) are named as the
orchestrator's own magnified read and are NOT quoted as engine readings.
"""
import json, os, sys, hashlib, shutil
from PIL import Image
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
CAP = os.path.join(WS, "scratch")
Image.MAX_IMAGE_PIXELS = None

M360 = "media/360_1908_birth_certificate_Frederick_Earle_Kilgore_Alexandria_Madison_IN.jpg"
M361 = "media/361_1910_census_Alexandria_Ward3_Madison_IN_ED0114_sheet9A_Kilgore_household.jpg"
SRCFILE = {M360: "n4_1908_birth_cert_frederick_earle_kilgore.jpg",
           M361: "n4_1910_census_alexandria_w3_madison_kilgore.jpg"}
CAPTURED = {M360: "2026-09-07T07:28:08", M361: "2026-09-07T07:27:21"}
ROUTE = {M360: "RT0015", M361: "RT0014"}

CAPTURE = ("captured 7 Sep 2026 (night run, lane A) through the research browser at native tile "
           "resolution after the route line was written")
READ_NOTE = ("Handwritten. Every word quoted from the hand carries two strong blind readers on the "
             "engine ledger (check Q); the printed form text is the orchestrator's read at "
             "magnification with the OCR cross-check. Fields not blind-read are named as such.")

def add_media(mid):
    name = mid.split("/", 1)[1]
    src = os.path.join(CAP, SRCFILE[mid])
    dst = os.path.join(WS, "snap", "main", "media", name)
    assert os.path.exists(src), src
    shutil.copyfile(src, dst)
    im = Image.open(dst); w, h = im.size
    t = im.copy(); t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16], (w, h)

def main():
    idmap = json.load(open(os.path.join(REC, "idmap.json"), encoding="utf-8"))
    P = {a: idmap["by_ahn"][str(a)] for a in (14, 28, 29)}
    print("ids:", P)

    src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    for m in (M360, M361):
        assert not any(s.get("id") == m for s in src), m
    sha, dims = {}, {}
    for m in (M360, M361):
        sha[m], dims[m] = add_media(m)
        print("media", m[:40], sha[m], dims[m])

    src.append({
        "id": M360, "image": M360, "thumb": "mediacat/360_t.jpg", "on_server": True,
        "caption": ("CAPTURED 7 Sep 2026 (night run, lane A; Ancestry native tile capture, 2580x2176) - "
                    "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF BIRTH, Registered No. 27970: "
                    "'FULL NAME OF CHILD Frederick Earle Kilgore', born Feb 14 1908 at Alexandria, "
                    "Monroe Township, Madison County, Indiana, W. Washington St, 3rd Ward; number in order "
                    "of birth 4. FATHER 'Elmer L. Kilgore' (the given name is DISPUTED between the two "
                    "blind readers - see the reading note), residence Alexandria, birthplace TIPTON CO. IND., "
                    "occupation Butcher, aged 25. MOTHER full maiden name 'Hazel Walker', residence Alexandria, "
                    "birthplace Howard Co. Ind., housekeeper, aged 22. Attending physician J. E. Hall, "
                    "Alexandria Ind.; filed Mar 2 1908. This is the FIRST document of any kind for ahn 28 and "
                    "ahn 29, who were carried on family prose alone, and it names both parents for Fred "
                    "himself (ahn 14). The father's age puts his birth about 1882-83 and his birthplace is "
                    "Tipton County - the county the chart's Charles Kilgore (ahn 56) sits in."),
        "repository": "Indiana Archives and Records Administration, via Ancestry collection 60871; " + CAPTURE,
        "citation": ("Indiana State Board of Health, Certificate of Birth no. 27970 (1908), Frederick Earle "
                     "Kilgore, Madison County, Monroe Township, Alexandria; Indiana Archives and Records "
                     "Administration, Births, Year 1908, Roll 012; Ancestry 'Indiana, U.S., Birth Certificates, "
                     "1907-1944', image 45385_358788-00978, record 6069658; " + CAPTURE + "."),
        "transcription": ("INDIANA STATE BOARD OF HEALTH - DIVISION OF VITAL STATISTICS - CERTIFICATE OF BIRTH - "
                          "Registered No. 27970 - PLACE OF BIRTH County of Madison - Township of Monroe - Village of "
                          "/ City of Alexandria - (No. W. Washington St; 3 Ward) - FULL NAME OF CHILD Frederick Earle "
                          "Kilgore - Sex of Child M. - Twin, triplet, or other? [blank] - Number in order of birth 4 - "
                          "Legitimate? yes - Date of Birth Feb 14 1908 - FATHER Full Name Elmer L. Kilgore - Residence "
                          "Alexandria - Color or Race White - Age at last Birthday 25 (Years) - Birthplace Tipton Co "
                          "Ind. - Occupation Butcher - MOTHER Full Maiden Name Hazel Walker - Residence Alexandria - "
                          "Color or Race White - Age at last Birthday 22 (Years) - Birthplace Howard Co Ind. - "
                          "Occupation House Keeper - Number of child of this mother 4 - Number of children of this "
                          "mother, now living 3rd - CERTIFICATE OF ATTENDING PHYSICIAN OR MIDWIFE - I hereby certify "
                          "that I attended the birth of above child, and that it occurred on Feb 14, 1908, at 10 A.M. "
                          "- (Signature) J. E. Hall, Physician - Dated 3/2 1908 - Address Alexandria Ind - Filed Mar 2 "
                          "1908 - HEALTH OFFICER / REGISTRAR"),
        "verified_against_image": READ_NOTE,
        "route_id": ROUTE[M360], "captured": CAPTURED[M360], "hand": "mixed",
        "transcription_note": ("The printed form text is transcribed with the handwriting, as the OCR cross-check "
                               "reads print (the 5 Sep lesson). DISPUTE, carried and not smoothed: on the father's "
                               "given name the two strong readers disagree - cowork-opus counts exactly two minims "
                               "and reads 'El[n|u]er', explicitly rejecting Elmer, which is also how Ancestry's index "
                               "renders it ('Elener'); cowork-fable counts three and reads 'Elmer', but then reads the "
                               "surname 'Kilyare' and rejects Kilgore. The 1910 census (image 361) is the second "
                               "document: there BOTH strong readers read the given name 'Elmer'. ELMER is adopted on "
                               "that agreement; the certificate's own dispute stays on the record. The mother's "
                               "birthplace 'Howard Co Ind.' has ONE strong reader only - the second run was VOID "
                               "because a control crop clipped a capital - so it is a LEAD and owes a re-ask; it is "
                               "not registered as a reading. The ages, occupations and residences are the "
                               "orchestrator's magnified read and have NOT been blind-read."),
        "people": [{"id": P[14], "basis": "event"}, {"id": P[28], "basis": "named"},
                   {"id": P[29], "basis": "named"}],
    })

    src.append({
        "id": M361, "image": M361, "thumb": "mediacat/361_t.jpg", "on_server": True,
        "caption": ("CAPTURED 7 Sep 2026 (night run, lane A; Ancestry native tile capture, 4004x2648) - "
                    "THIRTEENTH CENSUS OF THE UNITED STATES, 1910, State Indiana, County Madison, Monroe "
                    "Township, Alexandria Ward 3, Enumeration District 0114, sheet 9A, West Washington Street, "
                    "house 808, dwelling 286, family 292 - lines 36-41, the KILGORE household: 'Kilgore, Elmer' "
                    "Head M W 27 M1 7; Hazel Wife F W 25 M1 7 (4 children born, 4 living); Imogene Daughter F W "
                    "5 S; Russel Son M W 4 S; Fredrick Son M W 2 S; Ahwanah Daughter F W 3/12 S. The 1910 "
                    "schedule states RELATION TO HEAD OF HOUSE, so this names Fredrick (ahn 14) as SON of the "
                    "head for the person himself. Both strong readers read the head's given name 'Elmer', which "
                    "is what settles the dispute on his son's birth certificate (image 360). Elmer at 27 in "
                    "April 1910 was born about 1882-83."),
        "repository": "NARA microfilm T624 roll 364, via Ancestry collection 7884; " + CAPTURE,
        "citation": ("1910 U.S. census, Madison County, Indiana, population schedule, Monroe Township, "
                     "Alexandria Ward 3, enumeration district 0114, sheet 9A, dwelling 286, family 292, "
                     "Elmer Kilgore household; NARA microfilm publication T624, roll 364; Ancestry collection "
                     "7884, image 31111_4328259-01224, record 183510698; " + CAPTURE + "."),
        "transcription": ("THIRTEENTH CENSUS OF THE UNITED STATES: 1910 - POPULATION - STATE Indiana - COUNTY "
                          "Madison - TOWNSHIP OR OTHER DIVISION OF COUNTY Monroe Township - LOCATION Street, "
                          "avenue, road, etc: West Washington - NAME of each person whose place of abode on April "
                          "15, 1910, was in this family - RELATION Relationship of this person to the head of the "
                          "family - PERSONAL DESCRIPTION Sex / Color or race / Age at last birthday / Whether "
                          "single, married, widowed, or divorced / Number of years of present marriage / Mother of "
                          "how many children / Number now living || line 36: 808 286 292 Kilgore, Elmer - Head - M "
                          "W 27 M1 7 || line 37: Hazel - Wife - F W 25 M1 7 - 4 - 4 || line 38: Imogene - Daughter "
                          "- F W 5 S || line 39: Russel - Son - M W 4 S || line 40: Fredrick - Son - M W 2 S || "
                          "line 41: Ahwanah - Daughter - F W 3/12 S"),
        "verified_against_image": READ_NOTE,
        "route_id": ROUTE[M361], "captured": CAPTURED[M361], "hand": "mixed",
        "transcription_note": ("The printed column headings are transcribed with the handwriting (the OCR "
                               "cross-check reads print). Blind-read targets on this sheet: the head's name cell "
                               "(cen1910-head-name) and the relation cell on Fredrick's line "
                               "(cen1910-fredrick-relation). On the name cell both strong readers read the given "
                               "name 'Elmer'; the SURNAME is disputed between them - cowork-fable reads 'Kilgor' "
                               "with an unformed final e, cowork-opus reads the capital as H and leaves two letters "
                               "unresolved ('Hilg??r') - so the surname rests on the two documents together and on "
                               "the indexes, not on one blind read. The ages, marriage years and child counts are "
                               "the orchestrator's magnified read and have NOT been blind-read."),
        "people": [{"id": P[14], "basis": "event"}, {"id": P[28], "basis": "event"},
                   {"id": P[29], "basis": "named"}],
    })
    json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("sources ->", len(src))

    ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
    n = max(int(e["event_id"][1:]) for e in ev) + 1
    def E():
        nonlocal n
        i = "E%04d" % n; n += 1; return i

    e_birth = E(); e_par = E(); e_fa = E(); e_mo = E(); e_hh28 = E(); e_hh14 = E()
    ev.append({
        "event_id": e_birth, "type": "birth", "person_ahn": 14, "person_name": "Fred Kilgore",
        "date": "1908-02-14", "date_precision": "day",
        "place": "Alexandria, Monroe Township, Madison County, Indiana",
        "source_ids": [M360], "confidence": "CONFIRMED",
        "quote": ("Registered No. 27970 | FULL NAME OF CHILD Frederick Earle Kilgore | County of Madison | "
                  "Township of Monroe | City of Alexandria | Date of Birth Feb 14 1908"),
        "basis": ("His own Indiana birth certificate, image 360, captured at native resolution. The name, the "
                  "county, the township, the city and the date are on the certificate's face. Fred Kilgore (ahn "
                  "14) had no document of his own before this."),
        "read_by": ("Printed form text and the child's name read by the orchestrator at magnification; the "
                    "handwritten parent fields carry two strong blind readers each (check Q)."),
    })
    ev.append({
        "event_id": e_par, "type": "parentage", "person_ahn": 14, "person_name": "Fred Kilgore",
        "date": "1908-02-14", "date_precision": "day",
        "place": "Alexandria, Monroe Township, Madison County, Indiana",
        "source_ids": [M360, M361], "confidence": "CONFIRMED",
        "quote": ("FATHER Full Name Elmer L. Kilgore | MOTHER Full Maiden Name Hazel Walker  ||  "
                  "1910: Kilgore, Elmer - Head; Hazel - Wife; Fredrick - Son"),
        "basis": ("TWO documents name the relationship for Fred himself. (1) His own 1908 birth certificate "
                  "(image 360) names the father and the mother by full maiden name. (2) The 1910 census (image "
                  "361), whose schedule states RELATION TO HEAD OF HOUSE, enters him as SON in the household of "
                  "the head Elmer Kilgore, with Hazel as Wife - 'Son' agreed by both strong readers. So the link "
                  "14 -> 28 and 14 -> 29 is CONFIRMED under CONFIDENCE_POLICY on a record that names the "
                  "relationship for the person themselves, and it is corroborated by a second independent "
                  "document rather than resting on one. NAME DISPUTE, carried openly: on the certificate the two "
                  "strong readers split on the father's given name (cowork-opus 'El[n|u]er', matching Ancestry's "
                  "index 'Elener'; cowork-fable 'Elmer'); on the census BOTH read 'Elmer'. ELMER is adopted on "
                  "that agreement. The surname is disputed letter by letter in single reads (Kilgore / Kilyare / "
                  "Hilg??r / Kilgor) and rests on the two documents together with both indexes."),
        "read_by": ("Blind engine reads: bc1908-father-name, bc1908-mother-maiden, cen1910-head-name, "
                    "cen1910-fredrick-relation - each with a passing cowork-opus and cowork-fable run."),
    })
    ev.append({
        "event_id": e_fa, "type": "attribute", "person_ahn": 28, "person_name": "Elmer L. Kilgore",
        "date": "1908-02-14", "date_precision": "day",
        "place": "Tipton County, Indiana (birthplace as stated)",
        "source_ids": [M360], "confidence": "PROBABLE",
        "quote": "FATHER ... Birthplace Tipton Co Ind.",
        "basis": ("His son's 1908 birth certificate (image 360) gives the father's birthplace as TIPTON CO. IND. "
                  "- read blind by cowork-opus and cowork-fable, both controls passed, both agreeing "
                  "(bc1908-father-bplace). PROBABLE and not CONFIRMED because a birthplace on a child's "
                  "certificate is an informant statement about a third person, not that person's own record. "
                  "This is the first statement of any kind about where Elmer L. Kilgore was born, and it points "
                  "at the county the chart's Charles Kilgore (ahn 56) sits in. NOT blind-read, and so named as "
                  "the orchestrator's own magnified read: the same line gives his age as 25 and his occupation "
                  "as Butcher, which would put his birth about 1882-83; the 1910 census (image 361) gives his "
                  "age as 27, agreeing."),
        "read_by": "Blind engine read bc1908-father-bplace: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    ev.append({
        "event_id": e_mo, "type": "attribute", "person_ahn": 29, "person_name": "Hazel M. Walker",
        "date": "1908-02-14", "date_precision": "day",
        "place": "Alexandria, Madison County, Indiana",
        "source_ids": [M360], "confidence": "PROBABLE",
        "quote": "MOTHER Full Maiden Name Hazel Walker",
        "basis": ("Her son's 1908 birth certificate (image 360) gives the mother's full maiden name as HAZEL "
                  "WALKER - read blind by cowork-opus and cowork-fable, both controls passed, both agreeing "
                  "(bc1908-mother-maiden). The chart carried her as Hazel M. Walker on family prose with no "
                  "document; this is her first. The middle initial M is NOT on this certificate. OWED, and "
                  "deliberately not registered as a reading: the mother's BIRTHPLACE field on the same "
                  "certificate reads 'Howard Co Ind.' to cowork-fable, but the cowork-opus run was VOID because "
                  "a control crop clipped a capital, so it has one strong reader only and is a LEAD, not a fact. "
                  "Re-ask with a re-cut control. NOT blind-read: her age 22 and occupation House Keeper are the "
                  "orchestrator's magnified read; the 1910 census gives her age as 25."),
        "read_by": "Blind engine read bc1908-mother-maiden: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    ev.append({
        "event_id": e_hh28, "type": "household", "person_ahn": 28, "person_name": "Elmer L. Kilgore",
        "date": "1910-04", "date_precision": "month",
        "place": "Alexandria Ward 3, Monroe Township, Madison County, Indiana",
        "source_ids": [M361], "confidence": "CONFIRMED",
        "quote": ("Kilgore, Elmer - Head - M W 27 M1 7 | Hazel - Wife - F W 25 M1 7 - 4 - 4 | Imogene - "
                  "Daughter - F W 5 S | Russel - Son - M W 4 S | Fredrick - Son - M W 2 S | Ahwanah - Daughter "
                  "- F W 3/12 S"),
        "basis": ("1910 census, Alexandria Ward 3, E.D. 0114, sheet 9A, West Washington Street, house 808, "
                  "dwelling 286, family 292 (image 361). The head's given name ELMER was read blind by "
                  "cowork-opus and cowork-fable and both read it the same; the surname is disputed between them "
                  "and rests on the two documents together. Three children beside Fred - Imogene, Russel and "
                  "Ahwanah - each of whom has records of their own naming the same parents: the cheapest "
                  "corroboration route for ahn 28 and 29. NOT blind-read: the ages, the marriage year and the "
                  "child counts are the orchestrator's magnified read."),
        "read_by": "Blind engine read cen1910-head-name: cowork-opus and cowork-fable, controls passed; given name agreed, surname disputed.",
    })
    ev.append({
        "event_id": e_hh14, "type": "household", "person_ahn": 14, "person_name": "Fred Kilgore",
        "date": "1910-04", "date_precision": "month",
        "place": "Alexandria Ward 3, Monroe Township, Madison County, Indiana",
        "source_ids": [M361], "confidence": "CONFIRMED",
        "quote": "Fredrick - Son - M W 2 S",
        "basis": ("The 1910 schedule states RELATION TO HEAD OF HOUSE. Fredrick, aged 2, is entered as SON of "
                  "the head Elmer Kilgore (image 361). 'Son' was read blind by cowork-opus and cowork-fable, "
                  "controls passed, both agreeing. Aged 2 in April 1910 agrees with his birth on 14 Feb 1908 "
                  "(image 360)."),
        "read_by": "Blind engine read cen1910-fredrick-relation: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("events ->", len(ev), [e_birth, e_par, e_fa, e_mo, e_hh28, e_hh14])

    rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
    def R(rid, mid, box, scale, text, note, targets):
        rd.append({"reading_id": rid, "image": mid, "image_sha256": sha[mid],
                   "box_fractional": box, "scale": scale, "text_read": text, "note": note,
                   "hand": "handwritten", "engine_targets": targets})
    W360, H360 = dims[M360]; W361, H361 = dims[M361]
    R(e_par + "-father-name", M360,
      [round(445/W360, 4), round(812/H360, 4), round(1285/W360, 4), round(942/H360, 4)], 3,
      "Elmer L. Kilgore [DISPUTED: cowork-opus reads El[n|u]er and rejects Elmer; cowork-fable reads Elmer and reads the surname Kilyare]",
      ("Two strong readers, both controls passed, disagreeing. Adopted as ELMER on the 1910 census, where both "
       "strong readers read that given name. The dispute is recorded, not smoothed."),
      ["bc1908-father-name"])
    R(e_fa + "-father-birthplace", M360,
      [round(470/W360, 4), round(1110/H360, 4), round(1270/W360, 4), round(1240/H360, 4)], 3,
      "Tipton Co Ind.",
      "cowork-opus and cowork-fable, controls passed, agreed (one read the dash after Tipton as a t-bar, the other as a hyphen).",
      ["bc1908-father-bplace"])
    R(e_mo + "-mother-maiden-name", M360,
      [round(1490/W360, 4), round(815/H360, 4), round(2270/W360, 4), round(940/H360, 4)], 3,
      "Hazel Walker",
      "cowork-opus and cowork-fable, controls passed, agreed; both flag the writer's idiosyncratic k as the weak letter.",
      ["bc1908-mother-maiden"])
    R(e_hh28 + "-head-name", M361,
      [round(430/W361, 4), round(1918/H361, 4), round(910/W361, 4), round(1977/H361, 4)], 4,
      "Elmer [surname disputed: cowork-fable Kilgor, cowork-opus Hilg??r]",
      ("Two strong readers, controls passed. They AGREE on the given name Elmer and disagree on the surname's "
       "capital and its fifth and sixth letters; the surname rests on the birth certificate and both indexes as well."),
      ["cen1910-head-name"])
    R(e_hh14 + "-relation", M361,
      [round(915/W361, 4), round(2079/H361, 4), round(1135/W361, 4), round(2138/H361, 4)], 4,
      "Son",
      "cowork-opus and cowork-fable, controls passed, both high confidence, agreed.",
      ["cen1910-fredrick-relation"])
    json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("readings ->", len(rd))
    print("NEXT: identity blocks for ahn 14 and ahn 28 via tools/identity.py, then the gate.")
    print("EVENT_IDS", json.dumps({"birth": e_birth, "parentage": e_par, "father": e_fa,
                                   "mother": e_mo, "hh28": e_hh28, "hh14": e_hh14}))

if __name__ == "__main__":
    main()
