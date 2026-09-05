# -*- coding: utf-8 -*-
"""5 Sep 2026, afternoon session (Claude Fable 5.1, Cowork; lane A + lane C). The Graves line:
Margaret (ahn 47), wife of Nathaniel Birkinbine, identified on her own records as Margaret E. Graves,
born 26 Feb 1855 Davie Co., N.C., remarried Henry Simon 'Suman' Williams 1913, died 17 Jul 1935 Alexandria.
Registers media/328-337; adds ahn 94 Jacob Graves and ahn 95 Perlina P. (Casey) Graves; events for ahn 47,
46, 23, 92, 93, 94, 95; readings; settles C052; opens C053; logs N041/N042 (the two restricted marriage films).
Record edits ONLY in record/ at the workspace root (rule 25d)."""
import json, os, sys, re
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")

IMG328 = "media/328_Williams_Margaret_E_Graves_Birkinbine_1935_Indiana_death_certificate.jpg"
IMG329 = "media/329_Miller_Emma_Birkinbine_1929_Indiana_death_certificate.jpg"
IMG330 = "media/330_1860_census_Chinquepin_Davie_NC_p52_Graves_hh391.jpg"
IMG331 = "media/331_1870_census_Pipe_Creek_Madison_IN_p42_Graves_hh299.jpg"
IMG332 = "media/332_1910_census_Monroe_Twp_Madison_IN_ED108_sheet11B_Birkinbine.jpg"
IMG333 = "media/333_1920_census_Monroe_Twp_Madison_IN_ED122_sheet4B_Williams.jpg"
IMG334 = "media/334_Stephens_Rebecca_Ann_Birkinbine_1927_Indiana_death_certificate.jpg"
IMG335 = "media/335_1860_census_Lafayette_Twp_Madison_IN_p84_Birkinbine_hh603.jpg"
IMG336 = "media/336_negative_FamilySearch_film_004012339_Madison_marriages_v4-6_1891-1897_Image_Restricted.jpg"
IMG337 = "media/337_negative_FamilySearch_film_004012384_Madison_marriages_v24-26_1911-1914_Image_Restricted.jpg"
FS1913 = "familysearch:ark:/61903/1:1:XF7P-D1Y"
DIMS = {IMG328: (2732.0, 2464.0), IMG329: (2551.0, 2319.0), IMG330: (4716.0, 6556.0), IMG331: (3616.0, 4528.0),
        IMG332: (3950.0, 2648.0), IMG333: (4060.0, 2908.0), IMG334: (2632.0, 2580.0), IMG335: (4811.0, 6310.0)}
def fr(img, x0, y0, x1, y1):
    W, H = DIMS[img]
    return [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)]

CAPTURE = ("captured 5 Sep 2026 (afternoon session, lane A) through the research browser as native Ancestry tiles "
           "at full resolution")
READ_TYPED = ("Orchestrator read at 1.4x-3x from the full-resolution Ancestry tile capture (typewritten form; the typed "
              "entries are legible letter by letter, the handwritten physician's block is read as marked).")
READ_330 = ("Orchestrator read at 1x-3x from the full-resolution Ancestry tile capture (4716x6556); household lines "
            "23-29 controlled-read blind (engine target m330-graves-hh391-lines23-29): claude-opus passed both controls "
            "(Farmer; Clarksville read 'Clarence[uncertain]', within the engine's tolerance) and read 'Jacob Graves 32 M "
            "/ Pelina[?] P. 26 F / George W. 1 M / Sarah M. 7 F / Margaret[?] E. 5 F / Martha J[?]. S. 2 F / Baby 2/12 F' "
            "(George's age read 1 by the blind reader, 9 by the orchestrator: a 9 with a short flag); claude-sonnet VOID "
            "(failed the Clarksville control) - its unvoted reading agreed on every name and age. SINGLE passing reader.")
READ_331 = ("Orchestrator read at 1x-3x from the full-resolution Ancestry tile capture (3616x4528); lines 22-25 controlled-read blind "
            "(engine target m331-graves-hh299-lines22-25): claude-sonnet passed both controls and read 'Graves Emeline[e/o uncertain at pos 3] | 37 | F | W | Keeping house | 200 | North Carolina // Margaret | 14 | F | W | At home | North Carolina // M[i/a]rtha | 13 // Emma | 10'; claude-opus VOID on a control (unvoted: the mother's given name unresolvable, initial C/E, terminal a; Margaret 14, Martha 13, Emma 10, North Carolina). The mother's given name is therefore read three ways (orchestrator P[u]lina; sonnet Emeline; index Culina) and the personal-estate figure two ways (300 / 200); the daughters' names, ages and birthplaces agree across all readers.")
READ_332 = "Orchestrator read at 1x-3x from the full-resolution Ancestry tile capture (3950x2648); lines 92-93 controlled-read blind (engine target m332-birkinbine-lines92-93; verdicts in the source's verified_against_image)."
READ_333 = "Orchestrator read at 1x-3x from the full-resolution Ancestry tile capture (4060x2908); lines 71-72 controlled-read blind (engine target m333-williams-lines71-72; verdicts in the source's verified_against_image)."
READ_334 = "Orchestrator read at 1.4x-3x from the full-resolution Ancestry tile capture (2632x2580; handwritten entries on a typed form); the name block and the residence/burial block controlled-read blind (engine targets m334-stephens-name-block, m334-stephens-residence-burial; verdicts in the source's verified_against_image)."
READ_335 = "Orchestrator read at 1x-3x from the full-resolution Ancestry tile capture (4811x6310); lines 8-13 controlled-read blind (engine target m335-birkinbine-hh603-lines8-13; verdict in the source's verified_against_image)."

IDENTITY47 = ("IDENTITY of Margaret E. Williams (d. 1935) as the chart's ahn 47, Nathaniel Birkinbine's wife Margaret: "
              "(1) the 1880 census (image 227) has Nathaniel Birkinbine with wife Margaret, 24, born North Carolina, and "
              "daughters Emma J. 6, Rebecca A. 4, Nellie A. 1; (2) the 1910 census (image 332) has Nathaniel, 62, head, with "
              "wife Margaret, 55, born North Carolina, married 35 years, 3 children born, 2 living, Monroe Twp., Madison Co.; "
              "(3) Nathaniel's 1912 certificate (image 322) has informant Margret Birkinbine of Alexandria; (4) the Madison "
              "County marriage record of 18 Dec 1913 (FamilySearch index XF7P-D1Y of Madison Co. marriage record v. 24-26 "
              "p./ref. 385; film restricted, image 337) has Margaret Elizabeth Birkinbine, WIDOWED, born 26 Feb 1855 Davie "
              "Co., N.C., parents Jacob Graves and Perlina P. Casey, marrying Henry Simon Williams at Anderson; (5) the 1920 "
              "census (image 333) has Suman Williams, 52, head, with wife Margaret E., 65, born North Carolina, Monroe Twp.; "
              "(6) her daughter Emma (Birkinbine) Miller's 1929 certificate (image 329) names the mother 'Margaret Graves', "
              "born N. Carolina; (7) the 1935 certificate itself: Margaret E. Williams, born Feb. 26 1855 N.C., husband Suman "
              "Williams, informant Henry S. Williams, Alexandria, father Jacob Graves, buried Park View, Alexandria - the "
              "cemetery of Nathaniel's 1913 burial (image 322) and Emma's 1929 burial (image 329). One woman: the same "
              "birth date on the 1913 and 1935 records, the same husband on the 1913, 1920 and 1935 records, the same "
              "maiden name on the 1913 and 1929 records, and the same town throughout.")

def engine_summary(target_ids):
    """Verbatim verdicts from the engine ledger for the blind reads on this image (rule 26)."""
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
    out = []
    for tid in target_ids:
        rs = [r for r in runs if r.get("target_id") == tid]
        if not rs:
            out.append(f"{tid}: no engine run recorded"); continue
        for r in rs:
            st = r.get("status"); ans = (r.get("answer") or "").replace("\n", " ")
            ctl = r.get("controls") or r.get("control_results") or ""
            out.append(f"{tid} / {r.get('reader')}: {st}; answer: {ans}" + (f"; controls: {json.dumps(ctl, ensure_ascii=False)}" if ctl else ""))
    return "Blind controlled reads, engine ledger 5 Sep 2026 - " + " || ".join(out)

def main():
    # ---- negative ids first (they are referenced in notes written below)
    _ng = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
    _nums = [int(n["negative_id"][1:]) for n in _ng if re.fullmatch(r"N\d+", str(n.get("negative_id") or ""))]
    N_REBECCA, N_MARGARET = f"N{max(_nums)+1:03d}", f"N{max(_nums)+2:03d}"
    # ---- idmap.json: mint ids for the two new chart persons (build.py's rule: by ahn, in ahn order)
    p = os.path.join(REC, "idmap.json"); idmap = json.load(open(p))
    for a in (94, 95):
        if str(a) not in idmap["by_ahn"]:
            idmap["by_ahn"][str(a)] = f"P{idmap['next']:04d}"; idmap["next"] += 1
    json.dump(idmap, open(p, "w"), indent=1)
    P = {a: idmap["by_ahn"][str(a)] for a in (23, 46, 47, 92, 93, 94, 95)}
    print("ids:", P)

    # ---- sources.json
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    for i in (IMG328, IMG329, IMG330, IMG331, IMG332, IMG333, IMG334, IMG335, IMG336, IMG337, FS1913):
        assert not any(s.get("id") == i for s in src), i
    src.append({
      "id": IMG328, "image": IMG328, "thumb": "mediacat/328_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 2732x2464) · MARGARET E. "
                  "WILLIAMS'S OWN DEATH CERTIFICATE - the chart's ahn 47, Margaret, widow of Nathaniel Birkinbine, remarried "
                  "Williams in 1913. State of Indiana, Division of Public Health, Registered No. 21926; County Madison, "
                  "Township Monroe, Town Alexandria; FULL NAME Margaret E. Williams; Residence R.R. [?]2; F, W, Married; "
                  "husband Suman Williams; DATE OF BIRTH Feb. 26--1855; AGE 80 years 4 months 22 days (the arithmetic from "
                  "26 Feb 1855 to 17 Jul 1935 gives 80 y 4 m 21 d - one day apart, recorded as written); occupation "
                  "Domestic; BIRTHPLACE N.C.; FATHER Jacob Graves, birthplace Unknown; MOTHER maiden name a ditto mark "
                  "under 'Unknown', birthplace a ditto mark (the mother is NOT named on this paper); informant Henry S. "
                  "Williams, Alexandria; burial Park View, Alex., July 19 1935; undertaker R[o/y]ger C. Cipe, Alex.; "
                  "embalmed Yes, license 2883; filed 7/19/35 [initials]; DATE OF DEATH July 17th, 1935; attended from Jan. "
                  "1935 to July 17 1935, death at 3[:?]15 P.M.; cause Chr[onic] Endocarditis, contributory Apoplexy; "
                  "signed [H.] C. Runyan(?) M.D., 7/17/1935(?), Alex. Typed entries read letter by letter; the physician's "
                  "handwriting read as marked. Names transcribed AS READ."),
      "repository": ("Indiana State Board of Health via Ancestry collection 60716 (Indiana, U.S., Death Certificates, "
                     "1899-2017), Year 1935, Roll 10, image 45232_356172-00878, record 1187691; " + CAPTURE),
      "citation": ("State of Indiana, Division of Public Health, certificate of death no. 21926, Margaret E. Williams, "
                   "Monroe Twp. (Alexandria), Madison Co., 17 Jul 1935; Indiana Archives and Records Administration, Death "
                   "Certificates 1935, roll 10; Ancestry collection 60716 record 1187691, image 45232_356172-00878; " + CAPTURE + "."),
      "transcription": ("CERTIFICATE OF DEATH STATE OF INDIANA DIVISION OF PUBLIC HEALTH BUREAU OF VITAL STATISTICS · PLACE OF "
                        "DEATH County Madison · Township of Monroe · Town or City Alexandria · Registered No. 21926 · FULL NAME "
                        "Margaret E. Williams · Residence: No. R.R. [?]2 · SEX F · COLOR OR RACE W · Single, Married, Widowed or "
                        "Divorced Married · NAME OF HUSBAND OR WIFE Suman Williams · DATE OF BIRTH Feb. 26--1855 · AGE 80 years 4 "
                        "months 22 days · Trade, profession Domestic · BIRTHPLACE (State or country) N.C. · FATHER NAME Jacob Graves "
                        "· FATHER BIRTHPLACE Unknown · MOTHER MAIDEN NAME \" [ditto = Unknown] · MOTHER BIRTHPLACE \" [ditto] · "
                        "INFORMANT Henry S. Williams (Address) Alexandria · PLACE OF BURIAL OR REMOVAL Park View, Alex. Date July 19 "
                        "1935 · UNDERTAKER R[o/y]ger C. Cipe ADDRESS Alex. · WAS THE BODY EMBALMED? Yes · EMBALMER'S LICENSE No. 2883 · "
                        "Filed 7/19 [19]35 [initials] Health Officer or Deputy · MEDICAL CERTIFICATE OF DEATH · DATE OF DEATH July "
                        "17th, 1935 · I HEREBY CERTIFY, That I attended deceased from Jan. 1935 to July 17 1935 and that death "
                        "occurred, on the date stated above, at 3[:?]15 P.M. · The principal cause of death: Chr Endocarditis · Other "
                        "contributory causes: Apoplexy · (Signed) [H.] C. Runyan[?] M.D., 7/17, 193[5] (Address) Alex."),
      "attached_to": [P[47], P[46], P[94], P[95]],
      "verified_against_image": ("Typed certificate; orchestrator read at 1.4x-3x on the full-resolution capture, every "
                                 "field; the OCR cross-check in publish.py applies to typed sources. Ancestry's indexer read "
                                 "'Margaret E Gravos' for the maiden name and 'Jacob Gravos' for the father - the paper has "
                                 "Graves, the v of Graves typed cleanly. The physician's block is handwritten and read as marked."),
    })
    src.append({
      "id": IMG329, "image": IMG329, "thumb": "mediacat/329_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 2551x2319) · EMMA (BIRKINBINE) "
                  "MILLER'S DEATH CERTIFICATE - a daughter of Nathaniel and Margaret Birkinbine (Emma J., 6, in the 1880 "
                  "household, image 227), so a sister of the chart's Rebecca (ahn 23); her paper names her MOTHER'S MAIDEN NAME "
                  "'MARGARET GRAVES', born N. Carolina, and her father 'NATHINAL BERKINBINE', born Indiana. Indiana State "
                  "Board of Health, Registered No. 23616, County MADISON, Township MONROE, City ALEXANDRIA, R.R.#3; FULL NAME "
                  "EMMA MILLER; FEMALE, WHITE, MARRIED; husband WILLIAM MILLER; DATE OF BIRTH APRIL 21 1874; AGE 55 years 2 "
                  "months 12 days (the arithmetic from 21 Apr 1874 to 9 Jul 1929 gives 55 y 2 m 18 d; recorded as written); "
                  "HOUSEWIFE; BIRTHPLACE INDIANA; informant William E. Miller, Alexandria R.R. #3 (handwritten); filed 7/12 "
                  "[1929] H. C. Runyan, Health Officer; CORONER'S CERTIFICATE OF DEATH: DATE OF DEATH 7-9-1929, attended 7-4-1929 "
                  "to 7-9-1929, last saw alive 7-8-1929, death at 1[?] P.M.; cause Hemiplegia [L?H?], duration 5 ds; "
                  "contributory Mitral Stenosis, 3 yrs; signed L. F. Mobley[?] M.D., 7-11-1929, Summitville; PLACE OF BURIAL "
                  "PARK VIEW, CITY [Alexandria], JULY 12 1929; undertaker HERITAGE & SON, ALEXANDRIA, IND., embalmed YES, "
                  "license 1309. Typed entries read letter by letter; handwriting as marked. Names AS READ."),
      "repository": ("Indiana State Board of Health via Ancestry collection 60716, Year 1929, Roll 10, image 44494_350028-00623, "
                     "record 3640920; " + CAPTURE),
      "citation": ("Indiana State Board of Health, certificate of death no. 23616, Emma Miller, Monroe Twp. (Alexandria R.R. 3), "
                   "Madison Co., 9 Jul 1929; Indiana Archives and Records Administration, Death Certificates 1929, roll 10; "
                   "Ancestry collection 60716 record 3640920, image 44494_350028-00623; " + CAPTURE + "."),
      "transcription": ("Indiana State Board of Health CERTIFICATE OF DEATH · PLACE OF DEATH County of MADISON · Township of MONROE · "
                        "City of ALEXANDRIA, R.R.#3 · Registered No. 23616 · [PUNCHED stamp] · FULL NAME EMMA MILLER · SEX FEMALE · "
                        "Color or Race WHITE · MARRIED · NAME OF HUSBAND OR WIFE WILLIAM MILLER · DATE OF BIRTH APRIL 21 [1]874 · AGE "
                        "55 years 2 months 12 days · OCCUPATION HOUSEWIFE · BIRTHPLACE OF DECEASED INDIANA · NAME OF FATHER NATHINAL "
                        "BERKINBINE · BIRTHPLACE OF FATHER INDIANA · MAIDEN NAME OF MOTHER MARGARET GRAVES · BIRTHPLACE OF MOTHER "
                        "N.CAROLINA · (Informant) William E. Miller (Address) Alexandria, R.R. #3 · Filed 7/12 [19]29 H. C. Runyan · "
                        "CORONER'S CERTIFICATE OF DEATH · DATE OF DEATH 7-9-1929 · I HEREBY CERTIFY, That I attended deceased from "
                        "7-4-1929 to 7-9-1929, that I last saw h[e]r alive on 7-8-1929 and that death occurred, on the date stated "
                        "above, at 1[?] P.M. · THE CAUSE OF DEATH was as follows: Hemiplegia ([L?H?]) (Duration) 5 ds · Contributory "
                        "(Secondary) Mitral Stenosis (Duration) 3 yrs · (Signed) L. F. Mobley[?] M.D. 7-11-1929 (Address) Summitville · "
                        "PLACE OF BURIAL OR REMOVAL PARK VIEW, CITY · DATE OF BURIAL JULY 12 1929 · UNDERTAKER HERITAGE & SON · WAS THE "
                        "BODY EMBALMED? YES · ADDRESS ALEXANDRIA, IND. · EMBALMER'S LICENSE No. 1309"),
      "attached_to": [P[47], P[46]],
      "verified_against_image": ("Typed certificate; orchestrator read at 1.4x-3x on the full-resolution capture, every field. "
                                 "The typed parents' names are unambiguous: NATHINAL BERKINBINE / MARGARET GRAVES."),
    })
    src.append({
      "id": IMG330, "image": IMG330, "thumb": "mediacat/330_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4716x6556) · 1860 U.S. CENSUS, "
                  "Chinquepin District, Davie County, North Carolina, page 52, enumerated 25 June 1860 by W. H. Anderson, Ass't "
                  "Marshal, P.O. Clarksville: lines 23-29, dwelling 391, family 391 - Jacob Graves 32 M Farmer, personal estate "
                  "300, born N.C. [ditto]; Perlina P 26 F [cannot read/write column marked]; George W 9 M [attended school]; "
                  "Sarah M 7 F [attended school]; MARGARET E 5 F; Martha J. S. 2 F; Baby 2/12 F - every birthplace a ditto "
                  "for N.C. THE HOUSEHOLD OF THE CHART'S AHN 47 AS A CHILD: her 1913 marriage record (index) gives her birth as "
                  "26 Feb 1855 in Davie Co., N.C., to Jacob Graves and Perlina P. Casey, and her 1935 certificate (image 328) "
                  "names her father Jacob Graves. A census states no relationship; it is the corroborating household."),
      "repository": ("NARA M653 via Ancestry collection 7667 (1860 United States Federal Census), image 4237501_00052, record "
                     "41223575; " + CAPTURE),
      "citation": ("1860 U.S. census, Davie County, North Carolina, population schedule, Chinquepin District, page 52, "
                   "enumerated 25 Jun 1860, dwelling 391, family 391, Jacob Graves household (lines 23-29); NARA microfilm M653; "
                   "Ancestry collection 7667 record 41223575, image 4237501_00052; " + CAPTURE + "."),
      "transcription": ("SCHEDULE 1.-Free Inhabitants in Chinquepin Dist in the County of Davie State of N Carolina enumerated by "
                        "me, on the 25th day of June 1860. W. H. Anderson Ass't Marshal. Post Office Clarksville. Page No. 52 · "
                        "[line 23] 391 391 Jacob Graves 32 M [blank] Farmer [blank] 300 [ditto = N.C.] · [24] Perlina P 26 F [ditto] "
                        "[col. 13 marked 1] · [25] George W 9 M [ditto] [attended school 1] · [26] Sarah M 7 F [ditto] [attended "
                        "school 1] · [27] Margaret E 5 F [ditto] · [28] Martha J. S. 2 F [ditto] · [29] Baby 2/12 F [ditto] · "
                        "[line 1 of the page, the anchor of the dittos: 387 387 John Cranfield 50 M Farmer 200 N.C.]"),
      "attached_to": [P[47], P[94], P[95]],
      "verified_against_image": ("Blind controlled read, engine target m330-graves-hh391-lines23-29 (5 Sep 2026): claude-opus "
                                 "passed both controls and read 'L23: 391|371|Jacob Graves|32|M; L24: Pelina[?] P.|26|F; L25: "
                                 "George W.|1|M; L26: Sarah M.|7|F; L27: Margaret[?] E.|5|F; L28: Martha J[?]. S.|2|F; L29: "
                                 "Baby|2/12|F'; claude-sonnet VOID on the Clarksville control (its unvoted reading agreed on every "
                                 "name and age, George 9). Orchestrator: Jacob Graves 32, Perlina P 26, George W 9, Sarah M 7, "
                                 "Margaret E 5, Martha J. S. 2, Baby 2/12. Disagreement recorded: George's age (blind 1 / "
                                 "orchestrator 9; the digit has a short flag); the family number (blind 371 / orchestrator 391, "
                                 "matching the dwelling column). Neither touches the chart."),
    })
    src.append({
      "id": IMG331, "image": IMG331, "thumb": "mediacat/331_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 3616x4528) · 1870 U.S. CENSUS, "
                  "Pipe Creek Township, Madison County, Indiana, page 42, enumerated 26 July 1870 by J. W. McMahan, Ass't "
                  "Marshal, P.O. Frankton: lines 22-25, dwelling 299, family 294 - Graves [P/E/C]..lina 37 F W Keeping house, "
                  "personal estate [2/3]00, North Carolina [cannot write marked]; MARGARET 14 F W At home North Carolina [attended "
                  "school; cannot write]; Martha 13 F W At home North Carolina; Emma 10 F W At home North Carolina. The Graves "
                  "household ten years on, in the township where Margaret (ahn 47) is enumerated as Nathaniel Birkinbine's wife in "
                  "1880 (image 227); no Jacob in the household. The mother's given name is read three ways here - P[u]lina by the orchestrator, "
                  "Emeline by the blind reader who passed controls, Culina by Ancestry's indexer - and is left open; the 1860 sheet "
                  "has Perlina P., and the household is hers by the children (Margaret 14, Martha 13 and Emma 10 are the Margaret E 5, "
                  "Martha J. S. 2 and infant of 1860)."),
      "repository": ("NARA M593 via Ancestry collection 7163 (1870 United States Federal Census), image 4263408_00502, record "
                     "20604486; " + CAPTURE),
      "citation": ("1870 U.S. census, Madison County, Indiana, population schedule, Pipe Creek Township, page 42, enumerated 26 Jul "
                   "1870, dwelling 299, family 294, Graves household (lines 22-25); NARA microfilm M593; Ancestry collection 7163 "
                   "record 20604486, image 4263408_00502; " + CAPTURE + "."),
      "transcription": ("Page No. 42 · SCHEDULE 1.-Inhabitants in Pipe Creek Township, in the County of Madison, State of Indiana, "
                        "enumerated by me on the 26 day of July, 1870. Post Office: Frankton Indiana. J. W. McMahan, Ass't Marshal · "
                        "[line 22] 299 294 Graves [P/E/C]..lina 37 F W Keeping house [blank] [2/3]00 North Carolina [col. 17 cannot write: 1] · "
                        "[23] [ditto] Margaret 14 F W At home [blank] [blank] North Carolina [attended school 1] [cannot write X] · [24] "
                        "[ditto] Martha 13 F W At home North Carolina [1] [X] · [25] [ditto] Emma 10 F W At home North Carolina [1] [X]"),
      "attached_to": [P[47], P[95]],
      "verified_against_image": "ENGINE_331",
    })
    src.append({
      "id": IMG332, "image": IMG332, "thumb": "mediacat/332_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 3950x2648) · 1910 U.S. CENSUS, "
                  "Monroe Township, Madison County, Indiana, Supervisor's District 8, Enumeration District 108, Sheet 11 B, "
                  "enumerated 28 April 1910 by Ben H. Roby, street 'Alexandria and Muncie Pike' (left margin): lines 92-93, "
                  "dwelling 238, family 241 - Birkinbine Nathaniel, head, M W 62, M1, married 35 years, born Indiana, father "
                  "United States, mother United States, English, farmer, home farm, Oa [own account], yes yes, [owned] [free] "
                  "F[arm] 97; Margaret, wife, F W 55, M1, 35 years, 3 children born, 2 living, born North Carolina, father North "
                  "Carolina, mother North Carolina, English, none, yes yes. THE 1910 PAGE the record cited from the index only "
                  "until now (E0255 basis, ark:/61903/1:1:MKPV-46G): the identity bridge from the 1880 household to the 1912 "
                  "certificate, captured."),
      "repository": ("NARA T624 via Ancestry collection 7884 (1910 United States Federal Census), image 31111_4328259-01079, record "
                     "183504322; " + CAPTURE),
      "citation": ("1910 U.S. census, Madison County, Indiana, population schedule, Monroe Township, ED 108, sheet 11B, "
                   "enumerated 28 Apr 1910, dwelling 238, family 241, Nathaniel Birkinbine household (lines 92-93); NARA microfilm "
                   "T624; Ancestry collection 7884 record 183504322, image 31111_4328259-01079; FamilySearch index "
                   "ark:/61903/1:1:MKPV-46G; " + CAPTURE + "."),
      "transcription": ("THIRTEENTH CENSUS OF THE UNITED STATES: 1910-POPULATION · State Indiana · County Madison · Township Monroe "
                        "Township · Supervisor's District No. 8 · Enumeration District No. 108 · Sheet No. 11 B · Enumerated by me on "
                        "the 28th day of April 1910, Ben H. Roby, Enumerator · [margin] Alexandria and Muncie Pike · [line 92] 238 241 "
                        "Birkinbine Nathaniel head M W 62 M1 35 [blank] [blank] Indiana United States United States English farmer "
                        "home farm Oa no 0 yes yes [blank] [blank] [blank] R[?] F 97 · [line 93] [ditto] Margaret wife F W 55 M1 35 3 2 "
                        "North Carolina North Carolina North Carolina English none [blank] [blank] [blank] yes yes"),
      "attached_to": [P[46], P[47]],
      "verified_against_image": "ENGINE_332",
    })
    src.append({
      "id": IMG333, "image": IMG333, "thumb": "mediacat/333_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4060x2908) · 1920 U.S. CENSUS, "
                  "Monroe Township, Madison County, Indiana, Enumeration District 122, Sheet 4 B, enumerated 16 January 1920 by "
                  "Jesse T. Peck: lines 71-72, dwelling 95, family 95 - Williams Suman, head, O F [owned, free], M W 52, M, yes "
                  "yes, born Indiana, father N. Carolina, mother Indiana, English yes, Beaterman, Paper Mill, W[age worker], 510; "
                  "Margaret E., wife, F W 65, M, yes yes, born N. Carolina, father N. Carolina, mother N. Carolina, yes, none. "
                  "THE CHART'S AHN 47 AS MRS. WILLIAMS, six years after her 1913 remarriage (FamilySearch index XF7P-D1Y) and "
                  "fifteen years before her 1935 certificate (image 328), which names the husband 'Suman Williams'."),
      "repository": ("NARA T625 via Ancestry collection 6061 (1920 United States Federal Census), image 4300646_00666, record "
                     "10988824; " + CAPTURE),
      "citation": ("1920 U.S. census, Madison County, Indiana, population schedule, Monroe Township, ED 122, sheet 4B, "
                   "enumerated 16 Jan 1920, dwelling 95, family 95, Suman Williams household (lines 71-72); NARA microfilm T625; "
                   "Ancestry collection 6061 record 10988824, image 4300646_00666; " + CAPTURE + "."),
      "transcription": ("FOURTEENTH CENSUS OF THE UNITED STATES: 1920-POPULATION · State Indiana · County Madison · Township Monroe "
                        "Township · Enumeration District No. 122 · Sheet No. 4 B · Enumerated by me on the 16 day of January, 1920, "
                        "Jesse T. Peck, Enumerator · [line 71] X 95 95 Williams Suman head O F M W 52 M [blank] [blank] [blank] yes yes "
                        "Indiana [blank] N. Carolina [blank] Indiana [blank] yes Beaterman Paper Mill W 510 · [line 72] [ditto] Margaret "
                        "E. wife [blank] [blank] F W 65 M [blank] [blank] [blank] yes yes N. Carolina [blank] N. Carolina [blank] N. "
                        "Carolina [blank] yes none"),
      "attached_to": [P[47]],
      "verified_against_image": "ENGINE_333",
    })
    src.append({
      "id": IMG334, "image": IMG334, "thumb": "mediacat/334_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 2632x2580) · REBECCA ANN STEPHENS'S "
                  "DEATH CERTIFICATE (the chart's ahn 23, Rebecca Birkinbine, wife of Harry Stephens - identity discussed on the "
                  "event and in conflict C053). Indiana State Board of Health, Registered No. 17918; PLACE OF DEATH County of "
                  "Marion, Township of Wayne, City of Indianapolis, Central State Hosp[ital]; FULL NAME Rebecca Ann Stephens; F, "
                  "W, 'widow'; NAME OF HUSBAND Harry Stephens; DATE OF BIRTH 1876 (year only); AGE 51; OCCUPATION 'Patient in "
                  "State Hosp. for past 10 yrs.'; BIRTHPLACE Unk; FATHER Unk, birthplace Unk; MOTHER maiden name Unk, birthplace "
                  "Unk; informant R. McAdams(?), Central State Hosp.; filed JUN 18 1927 (stamp); DATE OF DEATH June 16 1927; "
                  "attended Apr 1 1927 to June 16 1927, last saw alive June 15 1927, death at 2:4[?] [A/P].M.; cause Pulmonary "
                  "Tuberculosis, contributory Chronic Insanity; signed R. McAdams(?) M.D., June 16 1927, Cent. State Hosp.; "
                  "LENGTH OF RESIDENCE at place of death 10 yrs; Former or Usual Residence Madison Co.; PLACE OF BURIAL I.O.O.F. "
                  "[cemetery], Alexandria, June 18 1927; undertaker Heritage & Son, Alexandria; embalmed Yes, license 2072. "
                  "Handwritten entries on a typed form, read as marked; names AS READ. THE PAPER NAMES NO PARENTS."),
      "repository": ("Indiana State Board of Health via Ancestry collection 60716, Year 1927, image 44494_350052-02424, record "
                     "4934988 (indexed 'Rebecca Ann Stephen'); " + CAPTURE),
      "citation": ("Indiana State Board of Health, certificate of death no. 17918, Rebecca Ann Stephens, Central State Hospital, "
                   "Indianapolis, Marion Co., 16 Jun 1927; Indiana Archives and Records Administration, Death Certificates 1927; "
                   "Ancestry collection 60716 record 4934988, image 44494_350052-02424; " + CAPTURE + "."),
      "transcription": ("Indiana State Board of Health CERTIFICATE OF DEATH · PLACE OF DEATH County of Marion · Township of Wayne · "
                        "[PUNCHED stamp] · City of Indianapolis Central State Hosp · Registered No. 17918 · FULL NAME Rebecca Ann "
                        "Stephens · SEX F · Color or Race W · Single, Married, Widowed or Divorced widow · NAME OF HUSBAND OR WIFE Harry "
                        "Stephens · DATE OF BIRTH [month blank] [day blank] 1876 · AGE 51 years · OCCUPATION Patient in State Hosp for "
                        "past 10 yrs. · BIRTHPLACE OF DECEASED Unk · NAME OF FATHER Unk · BIRTHPLACE OF FATHER Unk · MAIDEN NAME OF "
                        "MOTHER Unk · BIRTHPLACE OF MOTHER Unk · (Informant) R. McAdams[?] (Address) Central State Hosp · Filed JUN 18 "
                        "1927 [stamp] · [signature] Health Officer or Deputy · MEDICAL CERTIFICATE OF DEATH · DATE OF DEATH June 16 1927 "
                        "· I HEREBY CERTIFY, That I attended deceased from Apr 1, 1927 to June 16 1927, that I last saw h[e]r alive on "
                        "June 15 1927 and that death occurred, on the date stated above, at 2:4[?] [?]M. · THE CAUSE OF DEATH was as "
                        "follows: Pulmonary Tuberculosis · Contributory (Secondary) Chronic Insanity · (Signed) R. McAdams[?] M.D. June "
                        "16, 1927 (Address) Cent. Stat Hosp · LENGTH OF RESIDENCE At place of death 10 yrs · Former or Usual Residence "
                        "Madison Co. · PLACE OF BURIAL OR REMOVAL I.O.O.F. Alexandria · DATE OF BURIAL June 18 1927 · UNDERTAKER "
                        "Heritage & Son · WAS THE BODY EMBALMED? Yes · ADDRESS Alexandria · EMBALMER'S LICENSE No. 2072"),
      "attached_to": [P[23]],
      "verified_against_image": "ENGINE_334",
    })
    src.append({
      "id": IMG335, "image": IMG335, "thumb": "mediacat/335_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4811x6310) · 1860 U.S. CENSUS, "
                  "Lafayette Township, Madison County, Indiana, page 84 (stamped 311), enumerated 26 June 1860 by Henry J. Pyle, "
                  "Ass't Marshal, P.O. Anderson: lines 8-13, dwelling 603, family 603 - David B[u]rkenb[u]n[e] 35 M Farmer, "
                  "personal estate 150, born OHIO; Sarah Do 32 F Ia [Indiana] [cannot read/write marked]; Nath'n Do 12 M [ditto = "
                  "Ind.] [attended school]; Delila Do 8 F [ditto] [school]; John Do 4 M [ditto] [school]; Francis Do 11/12 M Ia. "
                  "DAVID BIRKINBINE'S SECOND ENUMERATION OF HIS OWN HOUSEHOLD (the first: 1850, image 324), again born OHIO - "
                  "which settles conflict C052 against the 1912 informant's 'Heny Co Ind'. Surname as the enumerator wrote it "
                  "(Ancestry's indexer: Buckenbun)."),
      "repository": ("NARA M653 via Ancestry collection 7667 (1860 United States Federal Census), image 4217608_00310, record "
                     "228323; FamilySearch index ark:/61903/1:1:M4N6-J7G ('Nathn Burkenbun'); " + CAPTURE),
      "citation": ("1860 U.S. census, Madison County, Indiana, population schedule, Lafayette Township, page 84 (stamped 311), "
                   "enumerated 26 Jun 1860, dwelling 603, family 603, David Birkinbine household (lines 8-13); NARA microfilm M653; "
                   "Ancestry collection 7667 record 228323, image 4217608_00310; " + CAPTURE + "."),
      "transcription": ("Page No. 84 · SCHEDULE 1.-Free Inhabitants in Lafayette Township in the County of Madison State of Indiana "
                        "enumerated by me, on the 26 day of June 1860. Henry J. Pyle Ass't Marshal. Post Office Anderson Ind. · [line 8] "
                        "603 603 David B[u]rkenb[u]n[e] 35 M [blank] Farmer [blank] 150 Ohio · [9] Sarah Do 32 F Ia [col. 13 marked 1] · "
                        "[10] Nath'n Do 12 M [ditto] [attended school 1] · [11] Delila Do 8 F [ditto] [1] · [12] John Do 4 M [ditto] [1] "
                        "· [13] Francis Do 11/12 M Ia"),
      "attached_to": [P[92], P[93], P[46]],
      "verified_against_image": "ENGINE_335",
    })
    src.append({
      "id": IMG336, "image": IMG336, "thumb": "mediacat/336_t.jpg", "on_server": True,
      "caption": ("SEARCH EVIDENCE 5 Sep 2026 · FamilySearch film 004012339 (FHL 2108302: Madison County, Indiana, Marriage "
                  "records, v. 4-6, 1891-1897 - the volume holding Harry Stephens x Rebecca Ann Birkinbine, 27 Jan 1896, v. 6 p. "
                  "82), opened in Derek's authenticated session: 'Image Restricted. Image access is typically determined by local "
                  "laws or the custodian who has the original document. To view these images: access the site at a FamilySearch "
                  "Center or a FamilySearch affiliate library.' Every one of the 990 images shows the padlock."),
      "repository": "FamilySearch, film 004012339 (DGS), ark:/61903/3:1:3Q9M-C9TK-5381-5 (image 1), screenshot 5 Sep 2026",
      "citation": ("FamilySearch, 'Madison County, Indiana marriages, 1880-1951' (Madison County Clerk; GSU microfilm 1997), "
                   "Film 2108302 / DGS 004012339, Marriage records v. 4-6, 1891-1897, image 1 of 990, https://www.familysearch.org/"
                   "search/film/004012339 - restricted notice viewed 5 Sep 2026."),
      "transcription": ("Film # 004012339 · Image Restricted · Image access is typically determined by local laws or the custodian "
                        "who has the original document. · Images Available · To view these images do one of the following: Access "
                        "the site at a FamilySearch Center. Access the site at a FamilySearch affiliate library. · OK"),
      "attached_to": [],
      "verified_against_image": "Screenshot of the live notice, taken in Derek's signed-in session (DerekMHunter shown at top right).",
    })
    src.append({
      "id": IMG337, "image": IMG337, "thumb": "mediacat/337_t.jpg", "on_server": True,
      "caption": ("SEARCH EVIDENCE 5 Sep 2026 · FamilySearch film 004012384 (FHL 2108434: Madison County, Indiana, Marriage "
                  "records, v. 24-26, 1911-1914 - the volume holding Henry Simon Williams x Margaret Elizabeth Birkinbine, 18 Dec "
                  "1913, reference 385, whose index names her parents Jacob Graves and Perlina P. Casey): the same 'Image "
                  "Restricted' notice, FamilySearch Center or affiliate library only. 966 images, every one padlocked."),
      "repository": "FamilySearch, film 004012384 (DGS), ark:/61903/3:1:3Q9M-C9TK-5NRN (image 1), screenshot 5 Sep 2026",
      "citation": ("FamilySearch, 'Madison County, Indiana marriages, 1880-1951' (Madison County Clerk; GSU microfilm 1997), "
                   "Film 2108434 / DGS 004012384, Marriage records v. 24-26, 1911-1914, image 1 of 966, https://www.familysearch.org/"
                   "search/film/004012384 - restricted notice viewed 5 Sep 2026."),
      "transcription": ("Film # 004012384 · Image Restricted · Image access is typically determined by local laws or the custodian "
                        "who has the original document. · Images Available · To view these images do one of the following: Access "
                        "the site at a FamilySearch Center. Access the site at a FamilySearch affiliate library. · OK"),
      "attached_to": [],
      "verified_against_image": "Screenshot of the live notice, taken in Derek's signed-in session.",
    })
    src.append({
      "id": FS1913, "image": None, "thumb": None, "on_server": False,
      "caption": ("INDEX ENTRY (image restricted online) · Madison County, Indiana, marriage record: Henry Simon Williams and "
                  "Margaret Elizabeth Birkinbine, 18 December 1913, Anderson, Madison County. FamilySearch's index of the county "
                  "record ('Indiana, Marriages, 1780-1992', ark:/61903/1:1:XF7P-D1Y): bride Margaret Elizabeth Birkinbmi [sic; "
                  "Birkinbine], widowed, born 26 Feb 1855, Davy [Davie] Co., North Carolina, age 58, FATHER Jacob Graves, MOTHER "
                  "Perlina P Casey; groom Henry Simon Williams; FHL film 2108434, reference 385. Ancestry's derivative index "
                  "('Indiana, U.S., Select Marriages Index, 1748-1993', 60281 record 297392) carries the same fields; Ancestry's "
                  "'Indiana, U.S., Marriage Index, 1800-1941' has 'M Berkinbine', b. 26 Feb 1855, m. 18 Dec 1913 Madison; the "
                  "Newspapers.com marriage index has 'Margaret Burkenbine', Alexandria, m. 18 Dec 1913 Anderson. HER OWN MARRIAGE "
                  "RECORD NAMING HER PARENTS - known through its index because the film (DGS 004012384) is restricted to "
                  "FamilySearch Centers (image 337)."),
      "repository": "FamilySearch, Indiana Marriages 1780-1992 (index of Madison County marriage record v. 24-26, ref. 385; FHL film 2108434 = DGS 004012384)",
      "citation": ("\"Indiana, Marriages, 1780-1992\", FamilySearch, ark:/61903/1:1:XF7P-D1Y, Margaret Elizabeth Birkinbmi in entry "
                   "for Henry Simon Williams, 18 Dec 1913, Anderson, Madison, Indiana; FHL film 2108434, reference ID 385; read "
                   "5 Sep 2026. Also Ancestry 60281 record 297392 (Indiana, U.S., Select Marriages Index, 1748-1993)."),
      "transcription": ("Name: Margaret Elizabeth Birkinbmi | Sex: F | Race: White | Marital Status: Widowed | Birth Date: 26 Feb 1855 | "
                        "Birth Place: Davy Co, North Carolina | Marriage Date: 18 Dec 1913 | Marriage Place: Anderson, Madison, Indiana | "
                        "Marriage Age: 58 | Father: Jacob Graves | Mother: Perlina P Casey | Spouse: Henry Simon Williams | FHL Film "
                        "Number: 2108434 | Reference ID: 385"),
      "attached_to": [P[47], P[94], P[95]],
      "verified_against_image": None,
      "image_pending": True,
      "image_pending_reason": ("The county record's film (FamilySearch DGS 004012384, Madison Co. marriage records v. 24-26, "
                               "1911-1914) is 'Image Restricted' online - viewable only at a FamilySearch Center or affiliate "
                               "library (image 337). Ancestry holds only index entries for this marriage (60281, 5059-series "
                               "marriage index, Newspapers.com marriage index); FamilySearch's 'Indiana Marriages, 1811-2019' "
                               "(1410397) returned no entry for it. The record is obtainable at a FamilySearch affiliate library "
                               "(Indiana State Library, Allen County Public Library) or from the Madison County Clerk, Anderson."),
      "capture_attempted": ("5 Sep 2026: (1) opened FamilySearch film 004012384 in Derek's signed-in session - 'Image Restricted', "
                            "FamilySearch Center / affiliate library only (image 337); (2) searched FamilySearch 'Indiana Marriages, "
                            "1811-2019' (1410397, the image-bearing collection) for Henry Simon Williams m. 1913 (2,126 loose hits, none "
                            "his), for Margaret Elizabeth Graves m. 1913 (286 loose hits, none hers), for Margaret + spouse Williams "
                            "1913-1935 Madison (132 hits, none hers) - no entry; (3) Ancestry marriage-category search 'Margaret "
                            "Birkinbine' 1913 Madison: five index-only hits (Newspapers.com marriage index x2, Indiana Marriage Index "
                            "1800-1941 x2, one Montana record not hers), no image collection."),
    })
    ENGINE = {"ENGINE_331": ["m331-graves-hh299-lines22-25"], "ENGINE_332": ["m332-birkinbine-lines92-93"],
              "ENGINE_333": ["m333-williams-lines71-72"], "ENGINE_334": ["m334-stephens-name-block", "m334-stephens-residence-burial"],
              "ENGINE_335": ["m335-birkinbine-hh603-lines8-13"]}
    for s in src:
        v = s.get("verified_against_image")
        if isinstance(v, str) and v in ENGINE:
            s["verified_against_image"] = ("Orchestrator read at 1x-3x on the full-resolution capture (every line transcribed above). " +
                                           engine_summary(ENGINE[v]))
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: 328-337 + FS1913 registered")

    # ---- persons.json
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    assert not any(x.get("ahn") in ([94], [95]) for x in ps)
    per = {a: next(x for x in ps if x.get("ahn") == [a]) for a in (23, 46, 47, 92, 93)}
    def add_src(a, ids):
        for i in ids:
            if i not in per[a]["source_ids"]: per[a]["source_ids"].append(i)
    add_src(47, [IMG328, FS1913, IMG329, IMG330, IMG331, IMG332, IMG333])
    add_src(46, [IMG332, IMG335, IMG329])
    add_src(23, [IMG334])
    add_src(92, [IMG335]); add_src(93, [IMG335])
    per[47]["name"] = "Margaret E. Graves"
    per[47]["life_string"] = "26 Feb 1855 Davie Co., N.C. - 17 Jul 1935 Alexandria, Madison Co., Ind."
    per[47]["notes"].append(
        "5 SEP 2026 (afternoon session): IDENTIFIED ON HER OWN RECORDS. Carried since 1880 as 'Margaret Birkenbine', wife "
        "of Nathaniel; she is Margaret E. GRAVES, born 26 Feb 1855 Davie Co., N.C. (1913 marriage index; 1935 certificate "
        "'Feb. 26--1855', N.C.), daughter of JACOB GRAVES (1935 certificate, image 328; 1913 marriage index) and PERLINA P. "
        "CASEY (1913 marriage index; the 1860 household, image 330). Widowed 1912, she married Henry Simon 'Suman' Williams "
        "at Anderson on 18 Dec 1913 (index XF7P-D1Y; 1920 census as his wife, image 333) and died as Margaret E. Williams at "
        "Alexandria on 17 Jul 1935, buried Park View (image 328). Her daughter Emma (Birkinbine) Miller's 1929 certificate "
        "(image 329) names the mother 'Margaret Graves', born N. Carolina. The chart name changes from Margaret Birkenbine "
        "to Margaret E. Graves (maiden name, the record's convention); 'Elizabeth' rests on the marriage index and Find a "
        "Grave only and is not carried in the name. Slots 94 and 95 filled (E_PARENTAGE47).")
    per[46]["notes"].append(
        "5 SEP 2026 (afternoon session): the 1910 census page (image 332) and the 1860 census of Lafayette Twp. (image 335, "
        "'Nath'n', 12, in David's household) captured at full resolution; his daughter Emma's 1929 certificate (image 329) "
        "names him 'NATHINAL BERKINBINE', born Indiana. His wife is Margaret E. Graves (ahn 47), married about 1875 (35 years "
        "in 1910).")
    per[23]["notes"].append(
        "5 SEP 2026 (afternoon session): HER OWN DEATH CERTIFICATE captured (image 334): Rebecca Ann Stephens, 51, born 1876, "
        "husband Harry Stephens, died 16 Jun 1927 at Central State Hospital, Indianapolis, after 10 years there; former "
        "residence Madison Co.; buried I.O.O.F. cemetery, Alexandria, 18 Jun 1927 by Heritage & Son (her father's and sister's "
        "undertakers). The paper names NO parents ('Unk' throughout, the hospital informant). Identity as the chart's Rebecca "
        "rests on name, birth year, husband, county and burial town; the paper's 'widow' (Harry lived to 1957) and its 'past 10 "
        "yrs' against the 1920 census that has Rebecca Ann in Harry's New Albany household (E0246) are conflict C053. The 46 x "
        "47 -> 23 link still waits on her own 1896 marriage record, whose film is restricted online (N_REBECCA).")
    per[92]["notes"].append(
        "5 SEP 2026 (afternoon session): the 1860 census of Lafayette Twp., Madison Co. (image 335) captured: David "
        "B[u]rkenb[u]n[e] 35, farmer, born OHIO, with Sarah 32 (Ind.), Nath'n 12, Delila 8, John 4, Francis 11/12. Two "
        "enumerations of his own household (1850, 1860) say Ohio; conflict C052 SETTLED for Ohio.")
    per[93]["notes"].append(
        "5 SEP 2026 (afternoon session): 'Sarah', 32, born Ia [Indiana], in David's household in the 1860 census of Lafayette "
        "Twp., Madison Co. (image 335); children Nath'n 12, Delila 8, John 4, Francis 11/12.")
    ps.append({"ahn": [94], "name": "Jacob Graves", "living": False,
               "life_string": "b. ~1828 North Carolina (aged 32 in 1860); not in the 1870 household", "life_parsed": None,
               "father_id": None, "mother_id": None, "source_ids": [IMG328, FS1913, IMG330],
               "notes": ["ADDED 5 Sep 2026 (afternoon session, lane A): NAME OF FATHER 'Jacob Graves' on his daughter Margaret's own "
                         "1935 death certificate (image 328; birthplace 'Unknown'), FATHER 'Jacob Graves' on her own 1913 marriage "
                         "record (FamilySearch index XF7P-D1Y; film restricted), and head of household 391, Chinquepin District, "
                         "Davie County, N.C., 25 Jun 1860, aged 32, farmer, born N.C., with Perlina P 26, George W 9, Sarah M 7, "
                         "Margaret E 5, Martha J. S. 2 and an infant (image 330). Not in the 1870 Pipe Creek household (image 331). "
                         "Routes: his death or estate (Davie Co., N.C., or Madison Co., Ind., 1860-1870); the 1850 census of Davie "
                         "Co.; the Graves-Casey marriage, Davie Co., c. 1849-51; Perlina's own later records."],
               "kin_raw": None})
    ps.append({"ahn": [95], "name": "Perlina P. (Casey) Graves", "living": False,
               "life_string": "b. ~1834 North Carolina (aged 26 in 1860; 37 in 1870); living 1870 Pipe Creek Twp., Madison Co., Ind.",
               "life_parsed": None, "father_id": None, "mother_id": None, "source_ids": [FS1913, IMG330, IMG331],
               "notes": ["ADDED 5 Sep 2026 (afternoon session, lane A): MOTHER 'Perlina P Casey' on her daughter Margaret's own 1913 "
                         "marriage record (FamilySearch index XF7P-D1Y of Madison Co. marriage record v. 24-26 ref. 385; the film is "
                         "restricted online, image 337 - the record's image is DEBT), 'Perlina P', 26, in Jacob Graves's 1860 "
                         "household with Margaret E 5 (image 330), and 'Graves [P/E/C]..lina', 37, keeping house, born North Carolina, "
                         "head of the 1870 Pipe Creek Twp. household with Margaret 14, Martha 13, Emma 10 (image 331). Margaret's "
                         "1935 certificate leaves the mother 'Unknown' (image 328). The maiden name CASEY rests on the marriage "
                         "index alone and is graded PROBABLE (E_CASEY). Routes: the marriage record image at a FamilySearch "
                         "affiliate library; her own death record (Madison Co., after 1870); the 1880 census; the Graves-Casey "
                         "marriage in Davie Co., N.C."],
               "kin_raw": None})
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 23, 46, 47, 92, 93 updated; 94, 95 added")

    # ---- events.json
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    nmax = max(int(e["event_id"][1:]) for e in ev if re.fullmatch(r"E\d+", e["event_id"]))
    ids = iter(f"E{n:04d}" for n in range(nmax + 1, nmax + 40))
    E = {}
    def nid(key):
        E[key] = next(ids); return E[key]
    M47 = "Margaret E. Graves (chart: Margaret Birkenbine until 5 Sep 2026; Margaret E. Williams on the certificate)"
    new = []
    # -- ahn 47 Margaret
    new.append({"event_id": nid("death47"), "type": "death", "person_ahn": 47, "person_name": M47,
      "date": "1935-07-17", "date_precision": "day", "place": "Alexandria, Monroe Township, Madison County, Indiana",
      "source_ids": [IMG328], "confidence": "CONFIRMED",
      "single_source_reason": "A state death certificate is the primary record of the death.",
      "basis": ("Her own certificate: FULL NAME Margaret E. Williams, died July 17th, 1935, Alexandria, Monroe Township, "
                "Madison County; the physician certifies the date (attended Jan. 1935 to July 17 1935). " + IDENTITY47),
      "quote": ("FULL NAME Margaret E. Williams · County Madison · Township of Monroe · Town Alexandria · DATE OF DEATH July 17th, "
                "1935 · death occurred, on the date stated above, at 3[:?]15 P.M. · Chr Endocarditis · Apoplexy"),
      "read_by": READ_TYPED,
      "note": ("FIRST DOCUMENT OF HER OWN ON THIS CARD, which carried only the 1880 household line. She died as Mrs. Williams: the "
               "certificate's husband is Suman Williams and its informant Henry S. Williams.")})
    new.append({"event_id": nid("birth47"), "type": "birth", "person_ahn": 47, "person_name": M47,
      "date": "1855-02-26", "date_precision": "day",
      "place": "Davie County, North Carolina (state on the 1935 certificate and three censuses; county on the 1913 marriage record, index)",
      "source_ids": [IMG328, FS1913, IMG330], "confidence": "PROBABLE",
      "basis": ("DATE OF BIRTH 'Feb. 26--1855' and BIRTHPLACE 'N.C.' on her own 1935 death certificate (informant her husband; "
                "secondary information: PROBABLE); the same date, 26 Feb 1855, and 'Davy Co, North Carolina' on her own 1913 "
                "marriage record (index XF7P-D1Y, her own statement at 58); 'Margaret E', 5, born N.C. [ditto], in Jacob Graves's "
                "household in Davie County on 25 Jun 1860 (image 330), which fits a birth in Feb 1855 exactly; 14 in Jul 1870 "
                "(image 331), 24 in 1880 (image 227), 55 in Apr 1910 (image 332), 65 in Jan 1920 (image 333) - all consistent. "
                "Arithmetic: 26 Feb 1855 to 17 Jul 1935 is 80 y 4 m 21 d; the certificate states 80 y 4 m 22 d, one day apart."),
      "quote": "DATE OF BIRTH Feb. 26--1855 · AGE 80 years 4 months 22 days · BIRTHPLACE (State or country) N.C.",
      "read_by": READ_TYPED + " " + READ_330})
    new.append({"event_id": nid("parentage47"), "type": "parentage", "person_ahn": 47, "person_name": M47,
      "date": "1935-07-17", "date_precision": "day", "place": "Alexandria, Madison County, Indiana",
      "source_ids": [IMG328, FS1913, IMG330], "confidence": "CONFIRMED",
      "parents": ["Jacob Graves", "Perlina P. Casey"],
      "basis": ("HER OWN RECORDS NAME HER PARENTS. (1) Her own 1935 death certificate (image 328), typed: FATHER 'Jacob Graves', "
                "birthplace 'Unknown'; MOTHER a ditto mark under 'Unknown' - the father named, the mother not. (2) Her own 1913 "
                "marriage record, Madison County marriage record v. 24-26 ref. 385, through FamilySearch's index XF7P-D1Y: "
                "Margaret Elizabeth Birkinbine, widowed, b. 26 Feb 1855 Davie Co., N.C., FATHER Jacob Graves, MOTHER Perlina P "
                "Casey. The record's own image is restricted online (FamilySearch Center only, image 337) and is carried as "
                "image-pending debt; the index is FamilySearch's transcription of the county record, and Ancestry's copy of it "
                "(60281 record 297392) reads the same. (3) An independent record agrees with both: the 1860 census of Chinquepin "
                "District, Davie County, N.C. (image 330) enumerates household 391 as Jacob Graves 32, farmer; Perlina P 26; "
                "George W 9; Sarah M 7; MARGARET E 5; Martha J. S. 2; Baby 2/12 - a Jacob + Perlina household with a Margaret E "
                "born about 1855 in North Carolina, which is this woman's stated birth date and state; and in 1870 the same "
                "mother (Graves, 37, given name read three ways, with the daughters Margaret 14, Martha 13, Emma 10 of the 1860 sheet's Margaret E 5, "
                "Martha J. S. 2 and infant) heads a Pipe Creek Twp., Madison Co., household (image 331), the "
                "township where Margaret is Nathaniel Birkinbine's wife in 1880 (image 227). CONFIDENCE_POLICY: a death "
                "certificate naming the deceased's parent and a marriage entry naming the bride's parents confirm the link; the "
                "father stands on both of her own records plus the household; the mother stands on the marriage record (index) "
                "plus the two households. The mother's MAIDEN NAME Casey rests on the marriage index alone and is graded PROBABLE "
                "as an attribute (E_CASEY); her given name Perlina P. is on three records. " + IDENTITY47),
      "quote": ("FULL NAME Margaret E. Williams · FATHER NAME Jacob Graves · FATHER BIRTHPLACE Unknown · MOTHER MAIDEN NAME \" "
                "[ditto = Unknown]  ||  1913 marriage record (index): Margaret Elizabeth Birkinbmi, Widowed, 26 Feb 1855, Davy Co, "
                "North Carolina, Father Jacob Graves, Mother Perlina P Casey, Spouse Henry Simon Williams  ||  1860 census, "
                "Chinquepin Dist., Davie Co., N.C.: 391 391 Jacob Graves 32 M Farmer 300 [N.C.] / Perlina P 26 F / George W 9 M / "
                "Sarah M 7 F / Margaret E 5 F / Martha J. S. 2 F / Baby 2/12 F"),
      "read_by": READ_TYPED + " Marriage record: index transcription (FamilySearch XF7P-D1Y; Ancestry 60281:297392), NO MAGNIFICATION POSSIBLE - the film is restricted online. " + READ_330,
      "note": ("THE 94 x 95 -> 47 LINK: two new persons on the chart, ahn 94 Jacob Graves and ahn 95 Perlina P. (Casey) Graves. "
               "Departure stated (CONFIDENCE_POLICY, standing obligations): the mother's name enters through the INDEX of her "
               "daughter's own marriage record because the record's film is restricted online; the record's image is logged as "
               "debt (source image_pending; N_MARGARET) and its capture at a FamilySearch affiliate library is the named next step. The "
               "1860 and 1870 households corroborate the mother's given name; the 1935 certificate leaves her 'Unknown'.")})
    new.append({"event_id": nid("marriage47"), "type": "marriage", "person_ahn": 47, "person_name": M47,
      "date": "1913-12-18", "date_precision": "day", "place": "Anderson, Madison County, Indiana",
      "source_ids": [FS1913, IMG333, IMG328], "confidence": "CONFIRMED",
      "spouse": "Henry Simon 'Suman' Williams", "spouse_name": "Henry Simon Williams",
      "basis": ("Her second marriage, a year after Nathaniel Birkinbine's death: Madison County marriage record v. 24-26 ref. 385 "
                "(FamilySearch index XF7P-D1Y): Margaret Elizabeth Birkinbine, widowed, 58, to Henry Simon Williams, 18 Dec 1913, "
                "Anderson. Two images corroborate the marriage: the 1920 census (image 333) has Margaret E., 65, born N. Carolina, "
                "wife of Suman Williams, 52, Monroe Twp.; her 1935 certificate (image 328) has husband 'Suman Williams' and "
                "informant 'Henry S. Williams', Alexandria. The Newspapers.com marriage index (via Ancestry) has 'Margaret "
                "Burkenbine', Alexandria, m. 18 Dec 1913 Anderson - a notice not yet captured. The record's image is restricted "
                "online (image 337)."),
      "quote": ("1913 marriage record (index): Margaret Elizabeth Birkinbmi, Widowed, Marriage Date 18 Dec 1913, Marriage Place "
                "Anderson, Madison, Indiana, Marriage Age 58, Spouse Henry Simon Williams  ||  1920 census: Williams Suman head "
                "M W 52 M ... / Margaret E. wife F W 65 M ... N. Carolina  ||  1935 certificate: NAME OF HUSBAND OR WIFE Suman "
                "Williams · INFORMANT Henry S. Williams Alexandria"),
      "read_by": "Index transcription (FamilySearch XF7P-D1Y; Ancestry 60281:297392), NO MAGNIFICATION POSSIBLE - film restricted online. " + READ_333 + " " + READ_TYPED,
      "note": "Her first marriage, to Nathaniel Birkinbine (ahn 46), c. 1875 (35 years married in April 1910, image 332), has no record found yet: Madison County marriage records 1865-1877 are the route (FamilySearch catalog 'Marriage supplement, Madison County, Indiana, 1865-1877')."})
    new.append({"event_id": nid("maiden47"), "type": "attribute", "person_ahn": 47, "person_name": M47,
      "date": "1929-07-09", "date_precision": "day", "place": "North Carolina (birthplace as stated on her daughter's certificate)",
      "source_ids": [IMG329, FS1913, IMG330], "confidence": "CONFIRMED",
      "basis": ("MAIDEN NAME OF MOTHER 'MARGARET GRAVES', BIRTHPLACE OF MOTHER 'N.CAROLINA' on her daughter Emma (Birkinbine) "
                "Miller's 1929 certificate (image 329, typed; informant William E. Miller) - an informant's statement about a parent, "
                "which alone would be PROBABLE; it agrees with her own 1913 marriage record (index: Margaret Elizabeth Graves, "
                "father Jacob Graves) and with the Graves household she is enumerated in as a child (image 330). Three records, "
                "one maiden name: CONFIRMED. Emma's identity as her daughter: 'Emma J.', 6, daughter, in Nathaniel and Margaret's "
                "1880 household (image 227); Emma Miller's certificate gives father 'NATHINAL BERKINBINE' and birth 21 Apr 1874 "
                "Indiana."),
      "quote": ("NAME OF FATHER NATHINAL BERKINBINE · BIRTHPLACE OF FATHER INDIANA · MAIDEN NAME OF MOTHER MARGARET GRAVES · "
                "BIRTHPLACE OF MOTHER N.CAROLINA"),
      "read_by": READ_TYPED})
    new.append({"event_id": nid("hh1860_47"), "type": "household", "person_ahn": 47, "person_name": M47,
      "date": "1860-06-25", "date_precision": "day", "place": "Chinquepin District, Davie County, North Carolina (dwelling 391, family 391)",
      "source_ids": [IMG330], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself, which is the record of the household.",
      "basis": ("1860 census, Chinquepin District, Davie County, N.C., enumerated 25 Jun 1860, dwelling 391, family 391, line 27: "
                "Margaret E, 5, female, born N.C. [ditto], in the household of Jacob Graves 32 with Perlina P 26, George W 9, Sarah M "
                "7, Martha J. S. 2 and an infant of 2 months. Identity: the Margaret E. Graves born 26 Feb 1855 in Davie Co. to "
                "Jacob Graves and Perlina P. Casey per her own 1913 marriage record (E_PARENTAGE47)."),
      "quote": "391 391 Jacob Graves 32 M Farmer 300 [N.C.] / Perlina P 26 F / George W 9 M / Sarah M 7 F / Margaret E 5 F / Martha J. S. 2 F / Baby 2/12 F",
      "read_by": READ_330})
    new.append({"event_id": nid("hh1870_47"), "type": "household", "person_ahn": 47, "person_name": M47,
      "date": "1870-07-26", "date_precision": "day", "place": "Pipe Creek Township, Madison County, Indiana (dwelling 299, family 294; P.O. Frankton)",
      "source_ids": [IMG331], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1870 census, Pipe Creek Township, Madison County, Indiana, enumerated 26 Jul 1870, dwelling 299, family 294, line 23: "
                "Margaret [Graves], 14, female, white, at home, born North Carolina, attended school, cannot write; in the household "
                "of Graves [P/E/C]..lina, 37, keeping house, born North Carolina, with Martha 13 and Emma 10. Identity: the same mother "
                "and two of the same children as the 1860 Davie County household (Perlina P; Margaret E 5; Martha 2), ten years on "
                "and moved to Indiana; the township is where Margaret is Nathaniel Birkinbine's wife in 1880 (image 227)."),
      "quote": "299 294 Graves [P/E/C]..lina 37 F W Keeping house [2/3]00 North Carolina / Margaret 14 F W At home North Carolina / Martha 13 F W At home North Carolina / Emma 10 F W At home North Carolina",
      "read_by": READ_331})
    new.append({"event_id": nid("hh1910_47"), "type": "household", "person_ahn": 47, "person_name": M47,
      "date": "1910-04-28", "date_precision": "day", "place": "Monroe Township, Madison County, Indiana (ED 108, sheet 11B, dwelling 238, family 241; Alexandria and Muncie Pike)",
      "source_ids": [IMG332], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1910 census, Monroe Township, Madison County, Indiana, enumerated 28 Apr 1910, line 93: Margaret, wife, F W 55, "
                "married once, 35 years, 3 children born, 2 living, born North Carolina, parents born North Carolina; line 92: "
                "Birkinbine Nathaniel, head, 62, farmer. The page FamilySearch's index MKPV-46G pointed at (cited index-only on "
                "E0255), now captured. 35 years married in 1910 puts the Birkinbine marriage about 1875; three children born, two "
                "living in 1910 (Emma and Rebecca alive; the third daughter of 1880, Nellie A., is the one to account for)."),
      "quote": "238 241 Birkinbine Nathaniel head M W 62 M1 35 Indiana United States United States English farmer home farm Oa / Margaret wife F W 55 M1 35 3 2 North Carolina North Carolina North Carolina English none",
      "read_by": READ_332})
    new.append({"event_id": nid("hh1920_47"), "type": "household", "person_ahn": 47, "person_name": M47,
      "date": "1920-01-16", "date_precision": "day", "place": "Monroe Township, Madison County, Indiana (ED 122, sheet 4B, dwelling 95, family 95)",
      "source_ids": [IMG333], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1920 census, Monroe Township, Madison County, Indiana, enumerated 16 Jan 1920, line 72: Margaret E., wife, F W 65, "
                "married, reads and writes, born N. Carolina, parents born N. Carolina; line 71: Williams Suman, head, owns free, M W "
                "52, born Indiana (father N. Carolina, mother Indiana), beaterman in a paper mill. Identity: Mrs. Henry Simon "
                "Williams per the 1913 marriage record (E_MARRIAGE47); the husband's given name is written Suman here and on her "
                "1935 certificate."),
      "quote": "X 95 95 Williams Suman head O F M W 52 M yes yes Indiana N. Carolina Indiana yes Beaterman Paper Mill W 510 / Margaret E. wife F W 65 M yes yes N. Carolina N. Carolina N. Carolina yes none",
      "read_by": READ_333})
    new.append({"event_id": nid("burial47"), "type": "burial", "person_ahn": 47, "person_name": M47,
      "date": "1935-07-19", "date_precision": "day", "place": "Park View Cemetery, Alexandria, Madison County, Indiana",
      "source_ids": [IMG328], "confidence": "CONFIRMED",
      "single_source_reason": "Her own certificate's burial block, completed by the undertaker.",
      "basis": ("Certificate: PLACE OF BURIAL OR REMOVAL 'Park View, Alex.', Date 'July 19 1935'; undertaker R[o/y]ger C. Cipe, "
                "Alex.; embalmed Yes, license 2883. The same cemetery as Nathaniel Birkinbine's burial in Jan 1913 (image 322, "
                "'Parkview') and Emma Miller's in Jul 1929 (image 329, 'PARK VIEW, CITY'). Ancestry's Find a Grave index (60525 "
                "record 39287859, memorial 73027188: Margaret Elizabeth Williams, maiden name Graves, 1855-1935, Park View Cemetery, "
                "Alexandria, spouses Henry Suman Williams and Nathaniel Birkinbine, children Rebecca Ann Stephens, Nellie A. "
                "Loosmore, Emma L. Miller) agrees; the stone itself is not yet captured."),
      "quote": "PLACE OF BURIAL OR REMOVAL Park View, Alex. Date July 19 1935 · UNDERTAKER R[o/y]ger C. Cipe ADDRESS Alex. · WAS THE BODY EMBALMED? Yes · EMBALMER'S LICENSE No. 2883",
      "read_by": READ_TYPED})
    # -- ahn 46 Nathaniel
    N46 = "Nathaniel Birkenbine (Birkinbine on the 1910 sheet; Nath'n B[u]rkenb[u]n[e] in 1860)"
    new.append({"event_id": nid("hh1910_46"), "type": "household", "person_ahn": 46, "person_name": N46,
      "date": "1910-04-28", "date_precision": "day", "place": "Monroe Township, Madison County, Indiana (ED 108, sheet 11B, dwelling 238, family 241; Alexandria and Muncie Pike)",
      "source_ids": [IMG332], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1910 census, Monroe Township, Madison County, Indiana, 28 Apr 1910, line 92: Birkinbine Nathaniel, head, male, "
                "white, 62, married once, 35 years, born Indiana, parents born United States, speaks English, farmer on a home farm, "
                "own account, reads and writes, owns his farm free of mortgage, farm schedule 97; wife Margaret 55. Age 62 in Apr "
                "1910 fits 22 Jun 1848 (E0256) - 61 by the census day, 62 by the enumeration date reckoned loosely; recorded as "
                "written. Identity: the man of the 1880 Pipe Creek household (image 227) and the 1912 certificate (image 322), same "
                "wife, same county, rare surname."),
      "quote": "238 241 Birkinbine Nathaniel head M W 62 M1 35 Indiana United States United States English farmer home farm Oa no 0 yes yes",
      "read_by": READ_332,
      "note": "This closes the index-only citation in E0255's basis (FamilySearch MKPV-46G): the page is image 332."})
    new.append({"event_id": nid("hh1860_46"), "type": "household", "person_ahn": 46, "person_name": N46,
      "date": "1860-06-26", "date_precision": "day", "place": "Lafayette Township, Madison County, Indiana (page 84, dwelling 603, family 603; P.O. Anderson)",
      "source_ids": [IMG335], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1860 census, Lafayette Township, Madison County, Indiana, enumerated 26 Jun 1860, line 10: Nath'n [ditto = "
                "B[u]rkenb[u]n[e]], 12, male, born [ditto = Indiana], attended school, in the household of David 35 (born Ohio) and "
                "Sarah 32 (born Indiana) with Delila 8, John 4 and Francis 11/12. Identity: the Nathaniel, 2, of David Birkinbine's "
                "1850 Henry County household (image 324), ten years on; the family's move to Madison County is where he lives from "
                "1880 to 1912 (images 227, 332, 322). FamilySearch indexed the line 'Nathn Burkenbun' (ark:/61903/1:1:M4N6-J7G)."),
      "quote": "603 603 David B[u]rkenb[u]n[e] 35 M Farmer 150 Ohio / Sarah Do 32 F Ia / Nath'n Do 12 M [ditto] / Delila Do 8 F / John Do 4 M / Francis Do 11/12 M Ia",
      "read_by": READ_335})
    # -- ahn 92 David, ahn 93 Sarah Ann
    new.append({"event_id": nid("hh1860_92"), "type": "attribute", "person_ahn": 92, "person_name": "David Birkinbine (B[u]rkenb[u]n[e] as the 1860 enumerator wrote it)",
      "date": "1860-06-26", "date_precision": "day", "place": "Lafayette Township, Madison County, Indiana (page 84, dwelling 603, family 603)",
      "source_ids": [IMG335], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself, which is the record of the household.",
      "basis": ("1860 census, Lafayette Township, Madison County, Indiana, 26 Jun 1860, line 8: David B[u]rkenb[u]n[e], 35, male, "
                "Farmer, no real estate, personal estate 150, born OHIO; with Sarah 32 (Ind.), Nath'n 12, Delila 8, John 4, Francis "
                "11/12. His second own enumeration, and the second to say Ohio (1850: image 324). Age 35 on 26 Jun 1860 puts the birth "
                "between 27 Jun 1824 and 26 Jun 1825, overlapping the 1850 sheet's 1823/1824 at 1824 (E0262). Identity: the David "
                "of the 1850 household (same wife's name, same son Nathaniel aged 2 then 12) and the father named on Nathaniel's "
                "1912 certificate (E0257)."),
      "quote": "603 603 David B[u]rkenb[u]n[e] 35 M Farmer 150 Ohio",
      "read_by": READ_335,
      "note": "Settles conflict C052 (birthplace): two enumerations of his own household, 1850 and 1860, both Ohio, against one informant statement of 1912."})
    new.append({"event_id": nid("hh1860_93"), "type": "attribute", "person_ahn": 93, "person_name": "Sarah Ann Carr (Sarah on the 1860 sheet)",
      "date": "1860-06-26", "date_precision": "day", "place": "Lafayette Township, Madison County, Indiana (page 84, dwelling 603, family 603)",
      "source_ids": [IMG335], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1860 census, Lafayette Township, Madison County, Indiana, 26 Jun 1860, line 9: Sarah [ditto = B[u]rkenb[u]n[e]], "
                "32, female, born Ia [Indiana], cannot read or write, in David's household with Nath'n 12, Delila 8, John 4, Francis "
                "11/12. Age 32 puts the birth 1827/1828, against 1826/1827 from the 1850 sheet (E0264) - a year apart, ordinary for "
                "census ages. Identity: the Sarah Ann, 23, of the 1850 household."),
      "quote": "Sarah Do 32 F Ia",
      "read_by": READ_335})
    # -- ahn 23 Rebecca
    R23 = "Rebecca Birkinbine (Rebecca Ann Stephens on the certificate)"
    new.append({"event_id": nid("death23"), "type": "death", "person_ahn": 23, "person_name": R23,
      "date": "1927-06-16", "date_precision": "day", "place": "Central State Hospital, Indianapolis, Wayne Township, Marion County, Indiana",
      "source_ids": [IMG334], "confidence": "PROBABLE",
      "basis": ("Her own certificate, if she is the chart's Rebecca: Rebecca Ann Stephens, female, white, 51, born 1876, husband "
                "Harry Stephens, died June 16 1927 at Central State Hospital, Indianapolis, where she had been a patient 10 years; "
                "former residence Madison Co.; buried I.O.O.F. cemetery, Alexandria, 18 Jun 1927 by Heritage & Son of Alexandria. "
                "IDENTITY, for: the chart's Rebecca is Rebecca Ann Birkinbine, born 1876 (4 in 1880, image 227), married Harry "
                "Stephens in Madison County in Jan 1896 (E0082), and Alexandria is her parents' town - her father was buried there "
                "by W. A. Heritage in Jan 1913 (image 322) and her sister Emma by Heritage & Son in 1929 (image 329); the FamilySearch "
                "tree profile Derek has worked (KL5W-3ZB) carries this death date. IDENTITY, against: the paper calls her 'widow' "
                "while Harry Stephens (ahn 22) lived until 1957 (E0237), and its 'past 10 yrs' in the hospital sits against the "
                "1920 census, which has 'Rebecca Ann', 42, as Harry's wife in his New Albany household in Jan 1920 (E0246). The "
                "informant is the hospital, not a relative (parents 'Unk'). Graded PROBABLE and carried in conflict C053 until "
                "the hospital's admission record or her stone settles who was where. The date of death itself is the physician's "
                "certification and is not in doubt for the woman who died."),
      "quote": ("FULL NAME Rebecca Ann Stephens · County of Marion · Township of Wayne · City of Indianapolis Central State Hosp · "
                "F · W · widow · NAME OF HUSBAND OR WIFE Harry Stephens · DATE OF BIRTH 1876 · AGE 51 years · Patient in State Hosp "
                "for past 10 yrs. · DATE OF DEATH June 16 1927 · Former or Usual Residence Madison Co."),
      "read_by": READ_334,
      "note": ("FIRST DOCUMENT OF HER OWN ON THIS CARD, which read 'Member trees only'. The paper names NO parents: 'Unk' in every "
               "parent field. The 46 x 47 -> 23 link therefore still rests on the 1880 household and waits on her own 1896 marriage "
               "record (Madison Co. v. 6 p. 82), whose film is restricted online (N_REBECCA, image 336). Her burial ground differs from her "
               "parents' (I.O.O.F. cemetery, not Park View).")})
    new.append({"event_id": nid("burial23"), "type": "burial", "person_ahn": 23, "person_name": R23,
      "date": "1927-06-18", "date_precision": "day", "place": "I.O.O.F. Cemetery, Alexandria, Madison County, Indiana",
      "source_ids": [IMG334], "confidence": "PROBABLE",
      "basis": ("Certificate: PLACE OF BURIAL OR REMOVAL 'I.O.O.F. Alexandria', DATE OF BURIAL June 18 1927, undertaker Heritage & "
                "Son, Alexandria, embalmed Yes, license 2072. PROBABLE with the death event (E_DEATH23): the burial is certain for "
                "the woman on the paper; her identity as the chart's Rebecca is the open question (C053)."),
      "quote": "PLACE OF BURIAL OR REMOVAL I.O.O.F. Alexandria · DATE OF BURIAL June 18 1927 · UNDERTAKER Heritage & Son · ADDRESS Alexandria · EMBALMER'S LICENSE No. 2072",
      "read_by": READ_334})
    # -- ahn 94 Jacob, ahn 95 Perlina
    new.append({"event_id": nid("hh1860_94"), "type": "attribute", "person_ahn": 94, "person_name": "Jacob Graves",
      "date": "1860-06-25", "date_precision": "day", "place": "Chinquepin District, Davie County, North Carolina (dwelling 391, family 391; P.O. Clarksville)",
      "source_ids": [IMG330], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself, which is the record of the household.",
      "basis": ("1860 census, Chinquepin District, Davie County, N.C., enumerated 25 Jun 1860 by W. H. Anderson, line 23: Jacob "
                "Graves, 32, male, Farmer, personal estate 300, born N.C. [ditto]; with Perlina P 26, George W 9, Sarah M 7, "
                "Margaret E 5, Martha J. S. 2, Baby 2/12. Identity: the Jacob Graves named as father on his daughter Margaret's own "
                "1913 marriage record and 1935 death certificate (E_PARENTAGE47) - the household holds a Margaret E born about "
                "1855 in N.C. with a Perlina. Blind reader (claude-opus, controls passed): 'Jacob Graves 32 M'."),
      "quote": "391 391 Jacob Graves 32 M Farmer 300 [N.C.]",
      "read_by": READ_330})
    new.append({"event_id": nid("birth94"), "type": "birth", "person_ahn": 94, "person_name": "Jacob Graves",
      "date": "1828", "date_precision": "year", "place": "North Carolina",
      "source_ids": [IMG330], "confidence": "PROBABLE",
      "basis": ("Age 32 on 25 Jun 1860 puts the birth between 26 Jun 1827 and 25 Jun 1828; recorded as 1828 for the chart, to be "
                "refined by his own record. Born N.C. per the enumerator (a ditto mark under the page's 'N.C.'). His daughter's 1935 "
                "certificate gives his birthplace 'Unknown'."),
      "quote": "391 391 Jacob Graves 32 M Farmer 300 [N.C.]",
      "read_by": READ_330})
    new.append({"event_id": nid("hh1860_95"), "type": "attribute", "person_ahn": 95, "person_name": "Perlina P. (Casey) Graves (Perlina P on the 1860 sheet)",
      "date": "1860-06-25", "date_precision": "day", "place": "Chinquepin District, Davie County, North Carolina (dwelling 391, family 391)",
      "source_ids": [IMG330, IMG331], "confidence": "CONFIRMED",
      "basis": ("1860 census, Chinquepin District, Davie County, N.C., 25 Jun 1860, line 24: Perlina P [Graves], 26, female, born "
                "N.C. [ditto], cannot read or write (column 13 marked), in Jacob Graves's household with Margaret E 5 (image 330); "
                "and 1870 census, Pipe Creek Township, Madison County, Indiana, 26 Jul 1870, line 22: Graves [P/E/C]..lina, 37, keeping "
                "house, personal estate 300, born North Carolina, cannot write, head of the household with Margaret 14, Martha 13, "
                "Emma 10 (image 331). Identity: the 'Perlina P Casey' named as mother on her daughter Margaret's own 1913 marriage "
                "record (E_PARENTAGE47). Two enumerations, one woman by the household: the same daughter Margaret "
                "(5, then 14) and Martha (2, then 13), the infant of 1860 as Emma 10, the same birthplace and a consistent age (26, then 37); the 1870 "
                "given name is read three ways (orchestrator P[u]lina, blind reader Emeline, index Culina) and is left open. Blind reader on the 1860 line (claude-opus, controls "
                "passed): 'Pelina[?] P.|26|F'."),
      "quote": "Perlina P 26 F [N.C.]  ||  299 294 Graves [P/E/C]..lina 37 F W Keeping house [2/3]00 North Carolina",
      "read_by": READ_330 + " " + READ_331})
    new.append({"event_id": nid("birth95"), "type": "birth", "person_ahn": 95, "person_name": "Perlina P. (Casey) Graves",
      "date": "1833/1834", "date_precision": "range", "place": "North Carolina",
      "source_ids": [IMG330, IMG331], "confidence": "PROBABLE",
      "basis": ("Age 26 on 25 Jun 1860 puts the birth between 26 Jun 1833 and 25 Jun 1834; age 37 on 26 Jul 1870 puts it between "
                "27 Jul 1832 and 26 Jul 1833 - the two enumerations overlap only at mid-1833 and are a year apart in the ordinary "
                "way; carried as 1833/1834. Born North Carolina on both sheets."),
      "quote": "Perlina P 26 F [N.C.]  ||  Graves [P/E/C]..lina 37 F W ... North Carolina",
      "read_by": READ_330 + " " + READ_331})
    new.append({"event_id": nid("casey95"), "type": "attribute", "person_ahn": 95, "person_name": "Perlina P. (Casey) Graves",
      "date": "1913-12-18", "date_precision": "day", "place": "Anderson, Madison County, Indiana (where the statement was recorded)",
      "source_ids": [FS1913], "confidence": "PROBABLE",
      "basis": ("MAIDEN NAME. 'Perlina P Casey' is the mother's name on her daughter Margaret's own 1913 marriage record, known "
                "through FamilySearch's index (XF7P-D1Y) because the county record's film is restricted online (image 337). The "
                "surname Casey appears on no other record yet - the 1860 and 1870 sheets give her married name only - so it is "
                "graded PROBABLE until the record's image is read at a FamilySearch affiliate library or a Graves-Casey marriage "
                "is found in Davie County, N.C. (c. 1849-1851)."),
      "quote": "1913 marriage record (index): Margaret Elizabeth Birkinbmi ... Father Jacob Graves, Mother Perlina P Casey",
      "read_by": "Index transcription (FamilySearch XF7P-D1Y; Ancestry 60281:297392), NO MAGNIFICATION POSSIBLE - the film is restricted online (image 337)."})
    # placeholders in basis/notes -> real ids
    repl = {"E_PARENTAGE47": E["parentage47"], "E_MARRIAGE47": E["marriage47"], "E_CASEY": E["casey95"], "E_DEATH23": E["death23"],
            "N_REBECCA": N_REBECCA, "N_MARGARET": N_MARGARET}
    def fix(o):
        if isinstance(o, str):
            for k, v in repl.items(): o = o.replace(k, v)
            return o
        if isinstance(o, list): return [fix(x) for x in o]
        if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
        return o
    new = fix(new)
    # E0255: note that the 1910 page is captured
    e255 = next(e for e in ev if e["event_id"] == "E0255")
    e255["note"] = (e255.get("note") or "") + (" | 5 SEP 2026 (afternoon): the 1910 census page cited index-only in the basis "
                                                 "(FamilySearch MKPV-46G) is now captured at full resolution as image 332 and "
                                                 f"recorded on {E['hh1910_46']}.")
    ev += new
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("events written:", ", ".join(f"{k}={v}" for k, v in E.items()))

    # ---- persons.json again: substitute event ids in the notes written above
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    ps = fix(ps)
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # ---- readings.json (crop coordinates, rule 22)
    crop.record(IMG328, fr(IMG328, 380, 600, 1450, 700), 1.5, "Margaret E. Williams", E["death47"] + "-fullname", note="FULL NAME, typed.")
    crop.record(IMG328, fr(IMG328, 1420, 830, 2480, 940), 1.5, "July 17th, 1935", E["death47"] + "-deathdate", note="DATE OF DEATH, typed.")
    crop.record(IMG328, fr(IMG328, 380, 990, 1450, 1210), 1.5, "Feb. 26--1855 / 80 years 4 months 22 days", E["birth47"] + "-dob-age", note="DATE OF BIRTH and AGE, typed; arithmetic gives 80 y 4 m 21 d.")
    crop.record(IMG328, fr(IMG328, 380, 1430, 1450, 1830), 1.6, "N.C. / Jacob Graves / Unknown / \" / \"", E["parentage47"] + "-parents", note="BIRTHPLACE, FATHER NAME and BIRTHPLACE, MOTHER MAIDEN NAME and BIRTHPLACE (ditto marks under Unknown), typed.")
    crop.record(IMG328, fr(IMG328, 380, 915, 1450, 1000), 1.5, "Suman Williams", E["marriage47"] + "-husband", note="NAME OF HUSBAND OR WIFE, typed.")
    crop.record(IMG328, fr(IMG328, 380, 1800, 1450, 2250), 1.4, "Henry S. Williams / Alexandria / Park View, Alex. / July 19 1935 / R[o/y]ger C. Cipe / Alex. / Yes / 2883", E["burial47"] + "-burial", note="Informant and burial block, typed.")
    crop.record(IMG329, fr(IMG329, 740, 520, 1400, 610), 1.5, "EMMA MILLER", E["maiden47"] + "-fullname", note="FULL NAME, typed.")
    crop.record(IMG329, fr(IMG329, 270, 1420, 1320, 1790), 1.5, "NATHINAL BERKINBINE / INDIANA / MARGARET GRAVES / N.CAROLINA", E["maiden47"] + "-parents", note="Parents block, typed.")
    crop.record(IMG329, fr(IMG329, 270, 890, 1320, 1160), 1.5, "APRIL 21 [1]874 / 55 2 12", E["maiden47"] + "-dob-age", note="Emma's DATE OF BIRTH and AGE, typed; arithmetic to 9 Jul 1929 gives 55 y 2 m 18 d.")
    crop.record(IMG329, fr(IMG329, 1310, 620, 2390, 1000), 1.4, "7-9-1929 / 7-4-1929 to 7-9-1929 / 7-8-1929", E["maiden47"] + "-deathdate", note="Emma's DATE OF DEATH and attendance, handwritten.")
    crop.record(IMG330, fr(IMG330, 330, 3880, 2050, 4720), 1, "391 391 Jacob Graves 32 M / Perlina P 26 F / George W 9 M / Sarah M 7 F / Margaret E 5 F / Martha J. S. 2 F / Baby 2/12 F", E["hh1860_47"] + "-lines23-29", note="Lines 23-29, names and ages; engine target m330-graves-hh391-lines23-29 (claude-opus passed; sonnet VOID).")
    crop.record(IMG330, fr(IMG330, 2000, 3880, 4716, 4720), 0.7, "Farmer / 300 / [ditto N.C.] x7 / school marks", E["hh1860_94"] + "-lines23-29-right", note="Lines 23-29, occupation, estate, birthplace dittos, school/literacy columns.")
    crop.record(IMG330, fr(IMG330, 330, 150, 4716, 700), 0.45, "Chinquepin Dist / Davie / N Carolina / 25th June 1860 / W. H. Anderson / Clarksville / Page No. 52", E["hh1860_47"] + "-header", note="Sheet header.")
    crop.record(IMG331, fr(IMG331, 250, 2610, 3100, 3000), 0.85, "299 294 Graves [P/E/C]..lina 37 F W Keeping house [2/3]00 North Carolina / Margaret 14 F W At home North Carolina / Martha 13 / Emma 10", E["hh1870_47"] + "-lines22-25", note="Lines 22-25; engine target m331-graves-hh299-lines22-25.")
    crop.record(IMG331, fr(IMG331, 250, 200, 3100, 600), 0.6, "Page No. 42 / Pipe Creek Township / Madison / Indiana / 26 July 1870 / Frankton Indiana / J. W. McMahan", E["hh1870_47"] + "-header", note="Sheet header.")
    crop.record(IMG332, fr(IMG332, 150, 2130, 3950, 2300), 1, "238 241 Birkinbine Nathaniel head M W 62 M1 35 Indiana United States United States English farmer home farm Oa / Margaret wife F W 55 M1 35 3 2 North Carolina x3 English none", E["hh1910_47"] + "-lines92-93", note="Lines 92-93, full width; engine target m332-birkinbine-lines92-93.")
    crop.record(IMG332, fr(IMG332, 150, 80, 3950, 300), 0.5, "Indiana / Madison / Monroe Township / SD 8 / ED 108 / Sheet 11 B / 28th April 1910 / Ben H. Roby", E["hh1910_47"] + "-header", note="Sheet header.")
    crop.record(IMG333, fr(IMG333, 200, 1440, 4060, 1590), 1, "X 95 95 Williams Suman head O F M W 52 M yes yes Indiana N. Carolina Indiana yes Beaterman Paper Mill W 510 / Margaret E. wife F W 65 M yes yes N. Carolina x3 yes none", E["hh1920_47"] + "-lines71-72", note="Lines 71-72, full width; engine target m333-williams-lines71-72.")
    crop.record(IMG333, fr(IMG333, 200, 130, 4060, 400), 0.5, "Indiana / Madison / Monroe Township / ED 122 / Sheet 4 B / 16 January 1920 / Jesse T. Peck", E["hh1920_47"] + "-header", note="Sheet header.")
    crop.record(IMG334, fr(IMG334, 700, 660, 2210, 760), 1.4, "Rebecca Ann Stephens", E["death23"] + "-fullname", note="FULL NAME, handwritten.")
    crop.record(IMG334, fr(IMG334, 320, 790, 1360, 1320), 1.4, "F / W / widow / Harry Stephens / 1876 / 51 / Patient in State Hosp for past 10 yrs.", E["death23"] + "-nameblock", note="Personal particulars; engine target m334-stephens-name-block.")
    crop.record(IMG334, fr(IMG334, 300, 330, 2060, 630), 1, "Marion / Wayne / Indianapolis Central State Hosp / 17918", E["death23"] + "-place", note="PLACE OF DEATH block.")
    crop.record(IMG334, fr(IMG334, 1360, 780, 2440, 890), 1.4, "June 16 1927", E["death23"] + "-deathdate", note="DATE OF DEATH, handwritten.")
    crop.record(IMG334, fr(IMG334, 300, 1490, 1370, 1970), 1.4, "Unk / Unk / Unk / Unk / Unk", E["death23"] + "-parents-unk", note="Birthplace and parents fields, all 'Unk'.")
    crop.record(IMG334, fr(IMG334, 1370, 1880, 2430, 2410), 1.4, "10 yrs / Madison Co. / I.O.O.F. Alexandria / June 18 1927 / Heritage & Son / Yes / Alexandria / 2072", E["burial23"] + "-residence-burial", note="Residence and burial block; engine target m334-stephens-residence-burial.")
    crop.record(IMG335, fr(IMG335, 250, 2000, 4811, 2750), 0.6, "603 603 David B[u]rkenb[u]n[e] 35 M Farmer 150 Ohio / Sarah Do 32 F Ia / Nath'n Do 12 M / Delila Do 8 F / John Do 4 M / Francis Do 11/12 M Ia", E["hh1860_92"] + "-lines8-13", note="Lines 8-13, full width; engine target m335-birkinbine-hh603-lines8-13.")
    crop.record(IMG335, fr(IMG335, 250, 60, 4811, 560), 0.4, "Page No. 84 / Lafayette Township / Madison / Indiana / 26 June 1860 / Henry J. Pyle / Anderson Ind", E["hh1860_92"] + "-header", note="Sheet header.")
    print("readings: 27 crops registered")

    # ---- conflicts.json: C052 settled; C053 opened
    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    c52 = next(c for c in cf if c.get("conflict_id") == "C052")
    c52["status"] = "SETTLED"
    c52["resolution"] = ("Ohio. Two enumerations of his own household say Ohio: 1850 Jefferson Twp., Henry Co. (image 324, aged 26) "
                         "and 1860 Lafayette Twp., Madison Co. (image 335, aged 35) - which is what resolves_if asked for. The 1912 "
                         "certificate's 'Heny Co Ind' was his daughter-in-law's statement 62 years after the first census; it stays "
                         "recorded on E0265 as informant variance. E0262 (birth, Ohio) may be raised from PROBABLE when a third record "
                         "of his own is read; the year stays a range.")
    c52["evidence"] = c52.get("evidence", []) + [IMG335]
    c52["settled"] = "2026-09-05"
    nums = [int(c["conflict_id"][1:]) for c in cf if re.fullmatch(r"C\d+", c.get("conflict_id") or "")]
    cid = f"C{max(nums)+1:03d}"
    cf.append({
      "conflict_id": cid, "status": "OPEN", "severity": "medium", "subject_ahn": 23, "subject_name": "Rebecca (Birkinbine) Stephens",
      "question": ("Is the Rebecca Ann Stephens who died at Central State Hospital, Indianapolis, on 16 Jun 1927 (image 334) the "
                   "chart's Rebecca Birkinbine, wife of Harry Stephens - and if so, where was she between 1917 and 1927?"),
      "positions": [
        {"claim": "She is the chart's Rebecca", "support": ("Rebecca Ann Stephens, born 1876, husband Harry Stephens, former residence "
                  "Madison Co., buried I.O.O.F. cemetery, Alexandria, by Heritage & Son - her parents' town and undertaker (images 322, "
                  "329); the FamilySearch profile KL5W-3ZB carries this death date."), "type": "record (her own certificate, hospital informant)"},
        {"claim": "The paper's 'widow' and 'past 10 yrs' do not fit", "support": ("Harry Stephens (ahn 22) died in 1957 (E0237), so she "
                  "was not a widow; and the 1920 census enumerates 'Rebecca Ann', 42, as Harry's wife in his New Albany household in "
                  "Jan 1920 (E0246), inside the ten years the certificate says she had been in the hospital."), "type": "records (1957 certificate; 1920 census)"}],
      "evidence": [IMG334, "media/319_1920_census_Stephens_Harry_RebeccaAnn_OliverF_NewAlbany.jpg", "media/305_Stephens_Harry_1957_Indiana_death_certificate.jpg"],
      "note": ("The hospital was the informant and knew no parents ('Unk'); 'widow' and '10 yrs' may be the institution's record, "
               "not fact. Her death and burial are carried PROBABLE (" + E["death23"] + ", " + E["burial23"] + "). Related: C050 "
               "(Harry's wives Rebecca / Anna / Margaret)."),
      "resolves_if": ("Central State Hospital admission registers (Indiana Archives and Records Administration) giving her admission "
                      "date and next of kin; her stone at the I.O.O.F. cemetery, Alexandria (Find a Grave lead); the 1920 census line "
                      "re-read at column level for Rebecca Ann's age and birthplace; a divorce or guardianship record, Floyd or Madison "
                      "Co., 1917-1927."),
      "opened": "2026-09-05"})
    cid2 = f"C{max(nums)+2:03d}"
    cf.append({
      "conflict_id": cid2, "status": "EXPLAINED", "severity": "low", "subject_ahn": 47, "subject_name": "Margaret E. Graves",
      "question": "Margaret's birth: 1856 (E0116, from the 1880 census age 24) against 26 Feb 1855 (" + E["birth47"] + ", her own 1913 marriage record and 1935 certificate)?",
      "positions": [
        {"claim": "1856", "support": "1880 census, Pipe Creek Twp. (image 227): Margaret, 24, in June 1880 - a birth between June 1855 and June 1856 (E0116).", "type": "record (census age)"},
        {"claim": "26 Feb 1855", "support": ("Her own 1913 marriage record (index XF7P-D1Y): born 26 Feb 1855 Davie Co., N.C.; her own 1935 death certificate "
                  "(image 328): Feb. 26--1855, aged 80 y 4 m 22 d; the 1860 census age 5 (image 330), the 1910 age 55 (image 332) and the 1920 age 65 "
                  "(image 333) all fit Feb 1855; the 1870 age 14 (image 331) fits 1855/1856."), "type": "records (her own statements; four other enumerations)"}],
      "evidence": ["media/227_1880_census_Pipe_Creek_Madison_IN_Birkinbine_household.jpg", IMG328, IMG330, IMG332, IMG333],
      "what_i_found": ("Ordinary census-age variance: the 1880 enumerator's 24 is one year low against a date she stated herself twice and that "
                       "four other enumerations support. The chart carries 26 Feb 1855 (" + E["birth47"] + ", PROBABLE) and E0116 stays on "
                       "the card as the 1880 reading. Named here so that check A sees the two events (E0116, " + E["birth47"] + ") logged."),
      "resolution": "Explained as informant/enumerator variance; the 26 Feb 1855 date stands (two of her own records).",
      "opened": "2026-09-05"})
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts: C052 settled;", cid, "opened;", cid2, "explained")

    # ---- negatives.json: the two restricted films
    p = os.path.join(REC, "negatives.json"); ng = json.load(open(p, encoding="utf-8"))
    n1, n2 = N_REBECCA, N_MARGARET
    ng.append({
      "negative_id": n1, "date": "2026-09-05", "ahn": 23,
      "searched_for": ("The IMAGE of Rebecca Ann Birkinbine's own marriage record, Harry Stephens x Rebecca Ann Birkinbine, 27 Jan "
                       "1896, Madison County marriage record v. 6 p. 82 (index XFWW-2T1, E0082) - the record that would name her "
                       "parents (46/47 -> 23 on a primary record) and Harry's (44/45 -> 22)."),
      "where": ("5 Sep 2026, Derek's signed-in FamilySearch session and Ancestry. (1) FamilySearch catalog, 'Madison County, Indiana "
                "marriages, 1880-1951' (Madison County Clerk; 30 microfilm rolls): the roll for vols. 4, 5 and 6 (1891 to 1897) is Film "
                "2108302 / DGS 004012339; opened: the restriction notice ('access is typically determined by local laws or the custodian ... "
                "FamilySearch Center or affiliate library') on the first frame and a padlock on every one of the 990 thumbnails (screenshot 336). (2) FamilySearch 'Indiana Marriages, 1811-2019' "
                "(1410397, the collection that carries record photographs): search Rebecca Berkenbide + spouse Harry -> 1 result, the "
                "1935 marriage of her son Frank Stephens (she is 'Mother of Groom'); search Rebecca Birkinbine~ marriage 1890 to 1900 "
                "Indiana -> 0 results; search Harry Stephens marriage 1895 to 1897 Madison -> 313 results, of which only the first "
                "result screen of sixteen (30 hits) was read, none the 1896 entry - NOT a complete sweep; the collection's browse "
                "waypoint list (service/cds/recapi/collections/1410397/waypoints, 71 county waypoints) has NO Madison County entry, so "
                "its Madison County photographs are only those linked to indexed records. (3) The index record XFWW-2T1 ('Indiana, "
                "Marriages, 1780-1992') carries no record photograph (re-verified). (4) Ancestry: the marriage-category search shows index "
                "collections only (Indiana Marriage Index 1800-1941; Select Marriages Index 1748-1993) for Madison County records of "
                "this era; no collection with record photographs."),
      "result": ("BLOCKED online, not absent: the record exists (v. 6 p. 82 per the index) and its film is digitized but restricted to "
                 "FamilySearch Centers and affiliate libraries. Whether the 1811-2019 collection holds this marriage is unknown "
                 "(the 313-hit sweep was not completed)."),
      "next": ("Read the film at a FamilySearch affiliate library (Indiana State Library, Indianapolis; Allen County Public Library, "
               "Fort Wayne; or the nearest FamilySearch Center) - film 004012339, v. 6 p. 82 - or order a copy from the Madison "
               "County Clerk, Anderson. Finish the 1811-2019 sweep of 'Stephens' marriages in Madison County 1896 (sixteen result screens)."),
      "source_ids": [IMG336],
      "coverage": None,
      "note": "Marked BLOCKED in the growth queue's sense: the blocker is named (a login the session cannot use - a FamilySearch Center's)."})
    ng.append({
      "negative_id": n2, "date": "2026-09-05", "ahn": 47,
      "searched_for": ("The IMAGE of Margaret Elizabeth (Graves) Birkinbine's own 1913 marriage record to Henry Simon Williams, Madison "
                       "County marriage record v. 24-26 ref. 385 (index XF7P-D1Y) - the record naming her parents Jacob Graves and "
                       "Perlina P. Casey (" + E["parentage47"] + ")."),
      "where": ("5 Sep 2026. (1) FamilySearch film 2108434 / DGS 004012384 (Marriage records vols. 24, 25, 26; 1911 to 1914) opened in "
                "Derek's signed-in session: the same restriction notice (FamilySearch Center or affiliate library only), a padlock on all 966 "
                "thumbnails (screenshot 337). (2) FamilySearch 'Indiana Marriages, 1811-2019' (1410397): Henry Simon Williams m. 1913 -> "
                "2,126 loose hits, first result screen read, none his; Margaret Elizabeth Graves m. 1913 -> 286 loose hits, first "
                "screen read, none hers; Margaret + spouse Williams 1913 to 1935 Madison -> 132 hits, first screen read, none hers "
                "(the place filter is not enforced by the search); the collection has no Madison County browse waypoint (see " + n1 + "). "
                "(3) Ancestry marriage-category search 'Margaret Birkinbine' 1913 Madison -> 5 hits, all index-only (Newspapers.com "
                "marriage index: 'Margaret Burkenbine', abt 1865, m. 18 Dec 1913 Anderson, residence Alexandria, and 'Margaret Elizabeth "
                "Birkinbine', abt 1913, Alexandria; Indiana Marriage Index 1800-1941: 'M Berkinbine' 18 Dec 1913 Madison, twice; one "
                "Montana record not hers)."),
      "result": ("BLOCKED online, not absent: the record exists (vols. 24, 25, 26, ref. 385; FHL film 2108434) and is restricted to FamilySearch "
                 "Centers. Its content is known from FamilySearch's index and Ancestry's copy of it; the parents' names stand on that "
                 "index (" + E["parentage47"] + ", " + E["casey95"] + ")."),
      "next": ("Read film 004012384 ref. 385 at a FamilySearch affiliate library or order from the Madison County Clerk. Capture the "
               "Newspapers.com marriage notice (Anderson paper, Dec 1913) through Derek's Newspapers.com login - a secondary record of "
               "the marriage."),
      "source_ids": [IMG337],
      "coverage": None,
      "note": "The same restriction covers the whole Madison County marriage series of 1880 to 1951 (30 microfilm rolls); every Madison County marriage record this project needs is FamilySearch-Center work."})
    json.dump(ng, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("negatives:", n1, n2, "logged")

if __name__ == "__main__":
    main()
