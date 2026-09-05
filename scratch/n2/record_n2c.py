# -*- coding: utf-8 -*-
"""5 Sep 2026, late afternoon (Claude Fable 5.1, Cowork; lane A + lane C). Second batch of the afternoon session:
William H. Stephens (ahn 44) on his own 1910 death certificate - parents Thomas Stephens and Elizabeth James (slots 88/89);
Felinda (ahn 45): the 1880 household lines and her 1888 death (index); the 1850 census of Davie Co., N.C. (Jacob Graves,
22, in George W. Graves's household - a lead for 188/189) and the Graves x Casey marriage of 7 Sep 1850 (county
register indexes). Registers media/338-341 and one index-only source; events for 44, 45, 88, 89, 94, 95; readings;
conflicts C055, C056. Record edits ONLY in record/ at the workspace root (rule 25d)."""
import json, os, sys, re
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")

IMG338 = "media/338_Stephens_William_H_1910_Indiana_death_certificate.jpg"
IMG339 = "media/339_1850_census_Davie_NC_p82_Graves_hh555.jpg"
IMG340 = "media/340_1850_Davie_NC_male_marriage_register_index_Graves_Casey.jpg"
IMG341 = "media/341_1850_Davie_NC_marriage_record_Graves_Casey_b.jpg"
IMG296 = "media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg"
FSDEATH45 = "familysearch:ark:/61903/1:1:VZ7V-MCJ"
DIMS = {IMG338: (4417.0, 2953.0), IMG339: (3618.0, 4262.0), IMG340: (4380.0, 5248.0), IMG341: (4280.0, 4980.0)}
def fr(img, x0, y0, x1, y1):
    W, H = DIMS[img]
    return [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)]
CAPTURE = "captured 5 Sep 2026 (afternoon session, lane A) through the research browser as native Ancestry tiles at full resolution"

def engine_summary(target_ids):
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
    out = []
    for tid in target_ids:
        rs = [r for r in runs if r.get("target_id") == tid]
        if not rs:
            out.append(f"{tid}: no engine run recorded"); continue
        for r in rs:
            ans = (r.get("answer") or "").replace("\n", " ")
            ctl = r.get("controls") or r.get("control_results") or ""
            out.append(f"{tid} / {r.get('reader')}: {r.get('status')}; answer: {ans}" + (f"; controls: {json.dumps(ctl, ensure_ascii=False)}" if ctl else ""))
    return "Blind controlled reads, engine ledger 5 Sep 2026 - " + " || ".join(out)

READ_338 = ("Orchestrator read at 1.2x-3x from the full-resolution Ancestry tile capture (4417x2953; handwritten entries on a "
            "typed form); the parents' names, the full name, the date of birth, the wife's name and the occupation controlled-read "
            "blind (engine targets m338-father-name, m338-mother-name, m338-fullname, m338-dob, m338-wife-name, m338-occupation; the "
            "verdicts are recorded in the source's verified_against_image).")
READ_339 = "Orchestrator read at 1x-3x from the full-resolution Ancestry tile capture (3618x4262); not yet controlled-read blind (a household lead, not a link)."
READ_34X = "Orchestrator read at 1x-2x from the full-resolution Ancestry tile capture (typed county index sheets; every letter legible)."
READ_296 = ("Engine band reads of the 1880 page (targets s1880-band4 sonnet and s1880-band4-decisive opus, controls passed, 4 Sep 2026; "
            "recorded on E0240): the household lines read at native resolution in full-width horizontal bands; the same crop re-registered "
            "here for these persons' own events.")
IDENTITY44 = ("IDENTITY of the deceased as the chart's ahn 44: the 1880 census of New Albany (image 296) has 'W. H. Sr', 50, born England, "
              "superintendent of a rolling mill, with wife Filinda, 47, and son Harry, 8 (our Harry, ahn 22, whose own SS-5 names his father "
              "William G Stephens and mother Felinda Johnson); this certificate has William H. Stephens, born England 11 Jan 1829 (aged "
              "50 in 1880 fits), widowed, wife Phelinda Stephens, an iron worker, at 1742 Shelby St., New Albany, informant Grant Stephens "
              "of New Albany - U. S. Grant, the son aged 16 in the 1880 household. One man: same name, same birthplace, same wife's name, "
              "same trade, same city, and his son as informant.")

def main():
    _ng = json.load(open(os.path.join(REC, "negatives.json"), encoding="utf-8"))
    # ---- idmap.json
    p = os.path.join(REC, "idmap.json"); idmap = json.load(open(p))
    for a in (88, 89):
        if str(a) not in idmap["by_ahn"]:
            idmap["by_ahn"][str(a)] = f"P{idmap['next']:04d}"; idmap["next"] += 1
    json.dump(idmap, open(p, "w"), indent=1)
    P = {a: idmap["by_ahn"][str(a)] for a in (22, 44, 45, 88, 89, 94, 95)}
    print("ids:", P)

    # ---- sources.json
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    for i in (IMG338, IMG339, IMG340, IMG341, FSDEATH45):
        assert not any(s.get("id") == i for s in src), i
    src.append({
      "id": IMG338, "image": IMG338, "thumb": "mediacat/338_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4417x2953) · WILLIAM H. STEPHENS'S OWN "
                  "DEATH CERTIFICATE - the chart's ahn 44, Harry Stephens's father. Indiana State Board of Health, Registered No. 5157 "
                  "[as read; faint], stamped 456 at top right; County of Floyd, Township of New Albany, City of New Albany, No. 1742 "
                  "Shelby St.; FULL NAME William H. Stephens; Male, White; DATE OF BIRTH January 11 1829; AGE 81 years 8 months 23 days "
                  "(11 Jan 1829 to 5 Oct 1910 is 81 y 8 m 24 d - a day apart, recorded as written); Widowed; NAME OF HUSBAND OR WIFE "
                  "Phelinda Stephens; BIRTHPLACE OF DECEASED England; NAME OF FATHER Thomas Stephens; BIRTHPLACE OF FATHER England; "
                  "MAIDEN NAME OF MOTHER Elizabeth [J]ames (the surname faint: read James by the orchestrator and Ancestry's indexer, left unresolved by the blind reader); BIRTHPLACE OF MOTHER England; OCCUPATION Iron [W/R]o[rk/ll]er; informant "
                  "Grant Stephens, New Albany; Health Officer Geo. C. Sh[?]m[?]er M.D., New Albany, Ind.; DATE OF DEATH Oct [5] 1910 "
                  "(the day digit is faint: Ancestry's indexer 5, FamilySearch's Indiana Death Index 4 - conflict C056); attended Sept "
                  "20 1910 to Oct 4 1910, last saw alive Oct [3] 1910, death at 11:20 [A/P].M.; cause [L]o[b]ar Pneumonia complicating "
                  "Bronchial Asthma, duration 10 [days]; contributory Chronic Cystitis; signed Wm. [P]ilg[o]re M.D., New Albany Ind.; "
                  "PLACE OF BURIAL Fairview [Cemetery], Oct 7 [19]10; undertaker [S]ellick Bros[?], license 118[4], New Albany; embalmed "
                  "Yes. The whole certificate is handwritten in one clerk's hand and faint; names transcribed AS READ."),
      "repository": ("Indiana State Board of Health via Ancestry collection 60716 (Indiana, U.S., Death Certificates, 1899-2017), Year 1910, "
                     "image 44494_350225-01490, record 3447271; " + CAPTURE),
      "citation": ("Indiana State Board of Health, certificate of death no. 5157 [as read], William H. Stephens, New Albany, Floyd Co., "
                   "5 Oct 1910; Indiana Archives and Records Administration, Death Certificates 1910; Ancestry collection 60716 record "
                   "3447271, image 44494_350225-01490; " + CAPTURE + "."),
      "transcription": ("Indiana State Board of Health CERTIFICATE OF DEATH · [SEE OTHER SIDE stamp] · [456 top right] · PLACE OF DEATH County "
                        "of Floyd · Township of New Albany · Village of [blank] · City of New Albany, No. 1742 Shelby St. · Registered No. "
                        "5157 [faint] · FULL NAME William H. Stephens · SEX Male · COLOR White · DATE OF BIRTH January 11 1829 · AGE 81 years "
                        "8 months 23 days · SINGLE, MARRIED, WIDOWED, OR DIVORCED Widowed · NAME OF HUSBAND OR WIFE Phelinda Stephens · "
                        "BIRTHPLACE OF DECEASED England · NAME OF FATHER Thomas Stephens · BIRTHPLACE OF FATHER England · MAIDEN NAME OF "
                        "MOTHER Elizabeth [J]ames · BIRTHPLACE OF MOTHER England · OCCUPATION OF DECEASED Iron [W/R]o[rk/ll]er · (Informant) "
                        "Grant Stephens (Address) New Albany · Geo. C. Sh[?]m[?]er M.D., New Albany Ind., Health Officer · MEDICAL CERTIFICATE "
                        "OF DEATH · DATE OF DEATH Oct [5] 1910 · I HEREBY CERTIFY, That I attended deceased from Sept 20 1910 to Oct 4 1910, "
                        "that I last saw h[im] alive on Oct [3] 1910 and that death occurred, on the date stated above, at 11:20 [?]M. · THE "
                        "CAUSE OF DEATH was as follows: [L]o[b]ar Pneumonia complicating Bronchial Asthma (Duration) 10 · Contributory "
                        "Chronic Cystitis · (Signed) Wm. [P]ilg[o]re M.D. (Address) New Albany Ind. · SPECIAL INFORMATION [blank] · PLACE OF "
                        "BURIAL OR REMOVAL Fairview · DATE OF BURIAL Oct 7 [19]10 · UNDERTAKER [S]ellick Bros[?] · No. OF LICENSE 118[4] · "
                        "ADDRESS New Albany · WAS THE BODY EMBALMED? Yes"),
      "attached_to": [P[44], P[45], P[88], P[89]],
      "verified_against_image": "ENGINE_338",
    })
    src.append({
      "id": IMG339, "image": IMG339, "thumb": "mediacat/339_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 3618x4262) · 1850 U.S. CENSUS, Davie "
                  "County, North Carolina, page 82 (stamped 411), enumerated 5 September 1850 by Burgess Gaither, Ass't Marshal: lines "
                  "16-18, dwelling 555, family 555 - George W. Graves 50 M Farmer, real estate 250, born Davie County; Margaret 56 F "
                  "[ditto Davie County] [cannot read & write marked]; JACOB 22 M [ditto = Farmer] [ditto Davie County]. THE HOUSEHOLD "
                  "JACOB GRAVES (ahn 94) LIVED IN AT 22, two days before his marriage to Patience Casey (7 Sep 1850, images 340, 341): a "
                  "George W. and Margaret Graves of the parents' generation - the LEAD for slots 188/189, not the proof (a census states no "
                  "relationship; the 1850 sheet has no relationship column). Jacob named his first son George W. (image 330). Note: the "
                  "capture shows two blurred patches on line 18 (the image as Ancestry serves it)."),
      "repository": ("NARA M432 via Ancestry collection 8054 (1850 United States Federal Census), image 4181075_00386, record 12699960; " + CAPTURE),
      "citation": ("1850 U.S. census, Davie County, North Carolina, population schedule, page 82 (stamped 411), enumerated 5 Sep 1850, "
                   "dwelling 555, family 555, George W. Graves household (lines 16-18); NARA microfilm M432; Ancestry collection 8054 "
                   "record 12699960, image 4181075_00386; " + CAPTURE + "."),
      "transcription": ("SCHEDULE I.-Free Inhabitants in [blank] in the County of Davie State of North Carolina enumerated by me, on the 5th "
                        "day of September 1850. Burgess Gaither Ass't Marshal · [82 / stamped 411] · [line 16] 555 555 George W. Graves 50 M "
                        "[blank] Farmer 250 Davie County · [17] Margaret 56 F [ditto] [col. 12 marked] · [18] Jacob 22 M [ditto = Farmer] "
                        "[ditto = Davie County] · [line 19] 556 556 John Turner 48 M Farmer 650 [ditto]"),
      "attached_to": [P[94]],
      "verified_against_image": "Orchestrator read at 1x-3x on the full-resolution capture; no blind read yet (the sheet is a lead for 188/189, not a link).",
    })
    src.append({
      "id": IMG340, "image": IMG340, "thumb": "mediacat/340_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4380x5248) · MALE INDEXED REGISTER OF "
                  "MARRIAGES, Davie County, North Carolina (the county's typed Cott index, sheet 96 series, G surnames), the entry '9 7 1850 "
                  "| Graves Jacob | Casey Patience' - JACOB GRAVES (ahn 94) MARRIED PATIENCE CASEY ON 7 SEP 1850 in Davie County. The same "
                  "sheet lists the county's other Graves marriages 1841-1852 (David x Sarah Jane Williams 1841; Willson x Caroline Booe 1842; "
                  "Nathan x Rebecca Booe 1844; Jeremiah x Elizabeth Graves 1845; Peter x Nancy Williams 1846; Alexander x Mariah Potts 1849; "
                  "Peter x Elizabeth Cope 1850; Jeremiah x Margaret Sutton 1850) - the Graves connection of Davie County, in which Jacob's "
                  "siblings should be found. A typed county register compiled from the marriage bonds; the bonds themselves are the primary "
                  "record (FamilySearch 'North Carolina, County Marriages, 1762-1979')."),
      "repository": ("North Carolina County Registers of Deeds (Davie County) via Ancestry collection 60548 (North Carolina, U.S., Marriage "
                     "Records, 1741-2011), image 42091_331566-00197, record 307834; " + CAPTURE),
      "citation": ("Davie County, North Carolina, Register of Deeds, Male Indexed Register of Marriages (Cott index), entry for Jacob Graves "
                   "and Patience Casey, 7 Sep 1850; North Carolina State Archives, Record Group 048, microfilm; Ancestry collection 60548 "
                   "record 307834, image 42091_331566-00197; " + CAPTURE + "."),
      "transcription": ("MALE INDEXED REGISTER OF MARRIAGES - Davie County, North Carolina · [Cott key table M-Z] · No. 96 · columns: 1. DATE "
                        "ISSUED 2. DATE MARRIED (Month Day Year) | 1. HUSBAND'S FULL NAME 2. BRIDE'S FULL NAME (SURNAME, GIVEN NAMES A-K, GIVEN "
                        "NAMES L-Z) | residences | race, birth date, age | by whom married, place | WITNESSES · [entries as typed:] 9 12 1838 "
                        "Granger John J / Curfuse Elizabeth · 12 7 1838 Gray E H / Reeves Patience · 12 16 1838 Grant Nathan T / Kerby Rebeca · "
                        "7 18 1839 Gray Thomas / Locke Eliza · 7 10 1839 Granger William / Shives Leah · 6 9 1840 Griffin Edward / V[e]atch "
                        "Sarah · 1 16 1840 Grooce Joseph W / Harris Clarissa, John Cheshire J P · 5 6 1841 Graves David / Williams Sarah Jane · "
                        "4 18 1842 Graves Willson / Booe Caroline · 1 31 1843 Griffin Charles / Taylor Penelopy · 12 4 1844 Green Fortune S / "
                        "Graves Letitia · 11 27 1844 Graves Nathan / Booe Rebecca · 3 20 1845 Graves Jeremiah / Graves Elizabeth · 3 17 1846 "
                        "Graves Peter / Williams Nancy · 5 6 1868 Gullet Richmond / Smith Mary A · 7 13 1849 Gullet William / Harris Margaret · "
                        "10 18 1849 Graves Alexander / Potts Mariah · 9 7 1850 GRAVES JACOB / CASEY PATIENCE · 9 19 1850 Graves Peter / Cope "
                        "Elizabeth · 9 3 1850 Graves Jeremiah / Sutton Margaret · 3 24 1852 Granger John J / Etchison Polly · 4 27 1852 Gullet "
                        "William / McDaniel Mary"),
      "attached_to": [P[94], P[95]],
      "verified_against_image": "Typed sheet; orchestrator read at 1x-2x on the full-resolution capture, every entry.",
    })
    src.append({
      "id": IMG341, "image": IMG341, "thumb": "mediacat/341_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4280x4980) · FEMALE INDEXED REGISTER OF "
                  "MARRIAGES, Davie County, North Carolina, sheet 13 (C surnames), the entry '9 7 1850 | Casey Patience | Graves Jacob (X) | "
                  "Witnesses: Nathan Graves (X), C Harbin' - the bride's-side entry for the same marriage: Jacob signed by mark (X); the "
                  "witness (bondsman) was NATHAN GRAVES, also by mark - the Nathan Graves who married Rebecca Booe in 1844 (image 340), a "
                  "probable brother; C. Harbin was the county clerk. The next entries on the sheet are other Davie County marriages of "
                  "1850-1858 (Cartner, Daywalt, Casper, Yost, Call, Casey Emeline x Jackson William F 1851, ...)."),
      "repository": ("North Carolina County Registers of Deeds (Davie County) via Ancestry collection 60548 (North Carolina, U.S., Marriage "
                     "Records, 1741-2011), image 42091_331568-00033, record 3946301; " + CAPTURE),
      "citation": ("Davie County, North Carolina, Register of Deeds, Female Indexed Register of Marriages (Cott index), sheet 13, entry for "
                   "Patience Casey and Jacob Graves, 7 Sep 1850, witnesses Nathan Graves and C. Harbin; North Carolina State Archives, Record "
                   "Group 048, microfilm; Ancestry collection 60548 record 3946301, image 42091_331568-00033; " + CAPTURE + "."),
      "transcription": ("13 · FEMALE INDEXED REGISTER OF MARRIAGES - Davie County, North Carolina · [Cott key table A-L] · columns: 1. DATE "
                        "ISSUED 2. DATE MARRIED | 1. BRIDE'S FULL NAME 2. HUSBAND'S FULL NAME | residences | race, birth date, age | by whom "
                        "married, place | WITNESSES · [first entry:] 9 7 1850 Casey Patience / Graves Jacob (X) · Witnesses Nathan Graves (X) / "
                        "C Harbin · [then:] 11 7 1850 Cartner Susanah / Daywalt David, Joseph Shive J P, Samuel Walker, W. Turner · 1 6 1851 "
                        "Casper Elizabeth L / Yost George M, James H. Binkley, A A Harbin · 3 31 1851 Cartner Margaret / Roberts Paschal · 4 16 "
                        "1851 Call Minerva / Foster Colman · 8 5 1851 Call Elizabeth Ann / Chaplin Solomon · 8 21 1851 Casey Emeline / Jackson "
                        "William F (X), Chas. Anderson J P, Phillip Jackson, C Harbin · [further entries 1852-1858 not transcribed here]"),
      "transcription_note": "The entries after Aug 1851 are unrelated Davie County marriages and were not transcribed; the sheet is captured whole.",
      "attached_to": [P[94], P[95]],
      "verified_against_image": "Typed sheet; orchestrator read at 1x-2x on the full-resolution capture.",
    })
    src.append({
      "id": FSDEATH45, "image": None, "thumb": None, "on_server": False,
      "caption": ("INDEX ENTRY (no image online) · Indiana Death Index, 1882-1920 (WPA index of the New Albany City Health Office death "
                  "register): Felinda Stephens, female, white, aged 55, died 15 Jan 1888, New Albany, Indiana; source book CH-15, page 90. "
                  "THE DEATH OF THE CHART'S AHN 45 (Felinda, 47, born Ohio in 1880 - aged 55 in Jan 1888 fits), which is why her husband is "
                  "'Widowed' on his 1910 certificate (image 338). Find a Grave's index (via FamilySearch, 'Filinda Jones Stephens, 1832-1888, "
                  "Fairview Cemetery, New Albany') agrees on the year and the cemetery and gives a maiden name JONES against the SS-5's "
                  "JOHNSON - a compiled memorial, noted, not a record."),
      "repository": "FamilySearch, Indiana Death Index 1882-1920 (Indiana WPA index cards; City Health Office, New Albany, book CH-15 p. 90)",
      "citation": ("\"Indiana, Death Index, 1882-1920\", FamilySearch, ark:/61903/1:1:VZ7V-MCJ, entry for Felinda Stephens, 15 Jan 1888, New "
                   "Albany; source book CH-15 p. 90, City Health Office, New Albany; read 5 Sep 2026."),
      "transcription": ("Name: Felinda Stephens | Sex: Female | Age: 55 yr | Race: W | Event Type: Death | Event Date: 15 Jan 1888 | Event Place: "
                        "New Albany, Indiana | Source Description: The source of this record is the book CH-15 on page 90 within the series "
                        "produced by the Indiana Works Progress Administration | Affiliate Repository Place: City Health Office, New Albany"),
      "attached_to": [P[45]],
      "verified_against_image": None,
      "image_pending": True,
      "image_pending_reason": ("The index entry carries 'No Image Available'; the register it indexes (New Albany City Health Office death "
                               "record book CH-15, p. 90) is not among FamilySearch's or Ancestry's imaged Indiana death collections (Ancestry "
                               "60716 begins 1899). The register is held by the Floyd County Health Department / Indiana Archives; a copy of "
                               "the 1888 entry is an errand, not a click."),
      "capture_attempted": ("5 Sep 2026: FamilySearch record VZ7V-MCJ opened in Derek's signed-in session - 'No Image Available', no camera "
                            "icon; Ancestry 60716 searched for a Stephens woman b. ~1833 d. 1899-1911 New Albany - none (the certificates "
                            "begin 1899, eleven years after this death); no Indiana county death-register image collection covers Floyd Co. "
                            "1888 on either site."),
    })
    ENGINE = {"ENGINE_338": ["m338-father-name", "m338-mother-name", "m338-fullname", "m338-dob", "m338-wife-name", "m338-occupation"]}
    for s in src:
        v = s.get("verified_against_image")
        if isinstance(v, str) and v in ENGINE:
            s["verified_against_image"] = "Orchestrator read at 1.2x-3x on the full-resolution capture (every field transcribed above). " + engine_summary(ENGINE[v])
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: 338-341 + FS death index registered")

    # ---- persons.json
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    assert not any(x.get("ahn") in ([88], [89]) for x in ps)
    per = {a: next(x for x in ps if x.get("ahn") == [a]) for a in (44, 45, 94, 95)}
    def add_src(a, ids):
        for i in ids:
            if i not in per[a]["source_ids"]: per[a]["source_ids"].append(i)
    add_src(44, [IMG338]); add_src(45, [IMG338, FSDEATH45]); add_src(94, [IMG339, IMG340, IMG341]); add_src(95, [IMG340, IMG341])
    per[44]["life_string"] = "11 Jan 1829 England - 5 Oct 1910 New Albany, Ind."
    per[44]["life_parsed"] = {"birth_year": 1829, "death_year": 1910}
    per[44].setdefault("notes", []).append(
        "5 SEP 2026 (afternoon session): HIS OWN DEATH CERTIFICATE captured at full resolution (image 338): William H. Stephens, born "
        "January 11 1829 England, died Oct [5] 1910 at 1742 Shelby St., New Albany, widowed, wife Phelinda Stephens, iron worker; NAME OF "
        "FATHER Thomas Stephens, born England; MAIDEN NAME OF MOTHER Elizabeth James, born England; informant Grant Stephens (his son "
        "U. S. Grant of the 1880 household). Slots 88 and 89 filled (E_PARENTAGE44). The day of death is in conflict with FamilySearch's "
        "death index (4 Oct) - C056. The 1880 household line is now his own event as well (E_HH1880_44).")
    per[45]["life_string"] = "~1833 Ohio - 15 Jan 1888 New Albany, Ind."
    per[45]["life_parsed"] = {"birth_year": 1833, "death_year": 1888}
    per[45].setdefault("notes", []).append(
        "5 SEP 2026 (afternoon session): her death - Felinda Stephens, 55, New Albany, 15 Jan 1888 - is in FamilySearch's Indiana Death Index "
        "1882-1920 (City Health Office book CH-15 p. 90; no image online, E_DEATH45), and her husband is 'Widowed' with wife 'Phelinda "
        "Stephens' on his 1910 certificate (image 338). Find a Grave (compiled) has her as 'Filinda Jones Stephens, 1832-1888, Fairview "
        "Cemetery' - JONES against the SS-5's JOHNSON; noted, not forced. The 1880 household line is now her own event (E_HH1880_45). "
        "Her parents (90/91): no record names them yet; routes - the 1888 register entry itself, the Stephens marriage (a West Virginia "
        "marriage index entry for a William H Stephens is Ancestry's hint), the 1850/1860 censuses of Ohio for a Johnson household.")
    per[94].setdefault("notes", []).append(
        "5 SEP 2026 (afternoon session, later): married PATIENCE CASEY on 7 Sep 1850 in Davie County (county register indexes, images 340 and "
        "341; Jacob signed by mark; bondsman Nathan Graves, by mark). Two days earlier the 1850 census (image 339) enumerated him, 22, farmer, "
        "in the household of George W. Graves, 50, and Margaret, 56, born Davie County - the candidate parents for slots 188/189 (a household "
        "only: PROBABLE, not extended). Routes: George W. Graves's estate or will (Davie Co., after 1850; FamilySearch 'North Carolina Estate "
        "Files, 1663-1979'), the original marriage bond (FamilySearch 'North Carolina, County Marriages, 1762-1979'), the 1840 census of Davie Co.")
    per[95].setdefault("notes", []).append(
        "5 SEP 2026 (afternoon session, later): the county's marriage register indexes her as PATIENCE CASEY, married Jacob Graves 7 Sep 1850, "
        "Davie County (images 340, 341), while the 1860 census has 'Perlina P' and the 1913 index 'Perlina P Casey' - the given name is in "
        "conflict (C055; 'Perlina Patience' would reconcile the P). The name on the card stays Perlina P. (Casey) Graves, the form her daughter's "
        "own record gives.")
    ps.append({"ahn": [88], "name": "Thomas Stephens", "living": False,
               "life_string": "born England (per his son's 1910 certificate); dates unknown", "life_parsed": None,
               "father_id": None, "mother_id": None, "source_ids": [IMG338],
               "notes": ["ADDED 5 Sep 2026 (afternoon session, lane A): NAME OF FATHER 'Thomas Stephens', born England, on his son William H. "
                         "Stephens's own 1910 Indiana death certificate (image 338; informant the grandson Grant Stephens; the blind reader read "
                         "'Thomas H. Stephens', the orchestrator no initial - the S-t of Stephens in this hand). Nothing else is "
                         "known of him yet. Routes: William's baptism c. 1829 in England (FreeREG, England Births and Christenings - needs the "
                         "parish; the 1851 English census if the family was still there), William's marriage to Felinda (Ancestry's 'West "
                         "Virginia Marriages Index' hint for a William H Stephens), the 1860 census of New Albany for a Thomas Stephens."],
               "kin_raw": None})
    ps.append({"ahn": [89], "name": "Elizabeth James", "living": False,
               "life_string": "born England (per her son's 1910 certificate); dates unknown", "life_parsed": None,
               "father_id": None, "mother_id": None, "source_ids": [IMG338],
               "notes": ["ADDED 5 Sep 2026 (afternoon session, lane A): MAIDEN NAME OF MOTHER 'Elizabeth [J]ames', born England, on her son "
                         "William H. Stephens's own 1910 Indiana death certificate (image 338) - the surname faint: James per the orchestrator and "
                         "Ancestry's indexer, unresolved by the blind reader; carried PROBABLE. Nothing else is known of her yet; the routes are "
                         "William's baptism and his parents' marriage in England (Stephens x James, c. 1820s)."],
               "kin_raw": None})
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 44, 45, 94, 95 updated; 88, 89 added")

    # ---- events.json
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    nmax = max(int(e["event_id"][1:]) for e in ev if re.fullmatch(r"E\d+", e["event_id"]))
    ids = iter(f"E{n:04d}" for n in range(nmax + 1, nmax + 40))
    E = {}
    def nid(k):
        E[k] = next(ids); return E[k]
    W44 = "William H. Stephens"
    F45 = "Felinda 'Filinda' (Johnson) Stephens (Phelinda on her husband's certificate)"
    new = []
    new.append({"event_id": nid("death44"), "type": "death", "person_ahn": 44, "person_name": W44,
      "date": "1910-10-05", "date_precision": "day", "place": "1742 Shelby Street, New Albany, Floyd County, Indiana",
      "source_ids": [IMG338], "confidence": "PROBABLE",
      "basis": ("His own certificate: William H. Stephens died at 1742 Shelby St., New Albany, in October 1910; the physician attended him "
                "from Sept 20 to Oct 4 1910 and certifies death 'on the date stated above, at 11:20'. The DAY digit of the DATE OF DEATH is "
                "faint: the orchestrator and Ancestry's indexer read 5; FamilySearch's Indiana Death Index (the city health office's WPA card) "
                "gives 4 Oct 1910 - conflict C056, so the date is PROBABLE to the day (the month and year are secure). " + IDENTITY44),
      "quote": ("FULL NAME William H. Stephens · County of Floyd · Township of New Albany · City of New Albany, No. 1742 Shelby St. · DATE OF "
                "DEATH Oct [5] 1910 · attended deceased from Sept 20 1910 to Oct 4 1910 · death occurred, on the date stated above, at 11:20 · "
                "[L]o[b]ar Pneumonia complicating Bronchial Asthma · Chronic Cystitis"),
      "read_by": READ_338,
      "note": "FIRST DOCUMENT OF HIS OWN ON THIS CARD (it carried only the 1880 household and his son's SS-5). C056 tracks the day (4 or 5 Oct)."})
    new.append({"event_id": nid("birth44"), "type": "birth", "person_ahn": 44, "person_name": W44,
      "date": "1829-01-11", "date_precision": "day", "place": "England",
      "source_ids": [IMG338], "confidence": "PROBABLE",
      "basis": ("DATE OF BIRTH 'January 11 1829' and BIRTHPLACE OF DECEASED 'England' on his own death certificate, informant his son Grant "
                "Stephens - secondary information: PROBABLE. Arithmetic: 11 Jan 1829 to 5 Oct 1910 is 81 y 8 m 24 d; the certificate states 81 y "
                "8 m 23 d (a day apart; to 4 Oct it would be exact). The 1880 census (image 296) has him 50, born England - 1829/1830; the "
                "card's '~1830' is refined to this date."),
      "quote": "DATE OF BIRTH January 11 1829 · AGE 81 years 8 months 23 days · BIRTHPLACE OF DECEASED England",
      "read_by": READ_338})
    new.append({"event_id": nid("parentage44"), "type": "parentage", "person_ahn": 44, "person_name": W44,
      "date": "1910-10-05", "date_precision": "day", "place": "New Albany, Floyd County, Indiana",
      "source_ids": [IMG338], "confidence": "CONFIRMED",
      "parents": ["Thomas Stephens", "Elizabeth James"],
      "single_source_reason": ("His own death certificate names his father and his mother's maiden name (CONFIDENCE_POLICY: a death certificate "
                               "naming the deceased's parents confirms the link). No second record names them yet; the corroboration owed is "
                               "his English baptism or his marriage record, named as routes on the new cards."),
      "basis": ("HIS OWN DEATH CERTIFICATE (image 338), in the clerk's hand: NAME OF FATHER 'Thomas Stephens', BIRTHPLACE OF FATHER 'England'; "
                "MAIDEN NAME OF MOTHER 'Elizabeth [J]ames', BIRTHPLACE OF MOTHER 'England'. Informant Grant Stephens, the deceased's son, naming "
                "his own grandparents. THE READINGS: the father read 'Thomas Stephens' by the orchestrator at 3x; the blind reader who passed "
                "controls (claude-opus) read 'Thomas H. Stephens' - the stroke it took for an initial H is, in the orchestrator's view, the S-t of "
                "Stephens as this clerk forms it (compare 'Phelinda Stephens' two lines above); claude-sonnet VOID on both controls. The mother read "
                "'Elizabeth [J]ames' by the orchestrator (the surname faint) and 'Elizabeth James' by Ancestry's indexer; the blind reader (claude-opus, "
                "controls passed) read 'Elizabeth' and left the surname unresolvable. So the link stands on the certificate - Thomas Stephens and an "
                "Elizabeth - while the maiden surname JAMES is the orchestrator's and the indexer's reading and is graded PROBABLE as an attribute "
                "(E_ATTR89), as Sarah Ann Carr's was (E0266). " + IDENTITY44),
      "quote": "FULL NAME William H. Stephens · NAME OF FATHER Thomas Stephens · BIRTHPLACE OF FATHER England · MAIDEN NAME OF MOTHER Elizabeth [J]ames · BIRTHPLACE OF MOTHER England",
      "read_by": READ_338,
      "note": ("THE 88 x 89 -> 44 LINK: two new persons on the chart, ahn 88 Thomas Stephens and ahn 89 Elizabeth James, both born England, "
               "on one record - the son's own certificate. Nothing else is known of either; England is the route.")})
    new.append({"event_id": nid("marital44"), "type": "marital_history", "person_ahn": 44, "person_name": W44,
      "date": "1910-10-05", "date_precision": "day", "place": "New Albany, Floyd County, Indiana",
      "source_ids": [IMG338, IMG296], "confidence": "CONFIRMED",
      "spouse": "Felinda 'Filinda' (Johnson) Stephens (ahn 45; dead since 1888, hence 'Widowed')", "spouse_name": "Phelinda Stephens",
      "basis": ("Certificate: 'Widowed'; NAME OF HUSBAND OR WIFE 'Phelinda Stephens'. The 1880 census (image 296) has the same couple in life: "
                "'W. H. Sr', 50, with 'Filinda', wife, 47. Two records, one marriage; her death in Jan 1888 (E_DEATH45) explains 'Widowed'."),
      "quote": "SINGLE, MARRIED, WIDOWED, OR DIVORCED Widowed · NAME OF HUSBAND OR WIFE Phelinda Stephens  ||  1880 census: W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House",
      "read_by": READ_338 + " " + READ_296})
    new.append({"event_id": nid("occ44"), "type": "attribute", "person_ahn": 44, "person_name": W44,
      "date": "1910-10-05", "date_precision": "day", "place": "New Albany, Floyd County, Indiana",
      "source_ids": [IMG338, IMG296], "confidence": "PROBABLE",
      "basis": ("OCCUPATION OF DECEASED read 'Iron [W/R]o[rk/ll]er' by the orchestrator (two words, the second not resolved between Worker and "
                "Roller); the 1880 census has him 'Supt Roll Mill' (image 296) and his son Harry was a 'catcher rolling mill' in 1900 (E0238). "
                "The blind read of the field is recorded in the source's verified_against_image; PROBABLE until it resolves."),
      "quote": "OCCUPATION OF DECEASED Iron [W/R]o[rk/ll]er  ||  1880 census: W. H. Sr M 50 Supt Roll Mill",
      "read_by": READ_338 + " " + READ_296})
    new.append({"event_id": nid("burial44"), "type": "burial", "person_ahn": 44, "person_name": W44,
      "date": "1910-10-07", "date_precision": "day", "place": "Fairview Cemetery, New Albany, Floyd County, Indiana",
      "source_ids": [IMG338], "confidence": "CONFIRMED",
      "single_source_reason": "His own certificate's burial block, completed by the undertaker.",
      "basis": ("Certificate: PLACE OF BURIAL OR REMOVAL 'Fairview', DATE OF BURIAL 'Oct 7 [19]10', undertaker '[S]ellick Bros[?]', license "
                "'118[4]', New Albany, embalmed Yes. Fairview Cemetery, New Albany, is where FamilySearch's Find a Grave index places him "
                "('William H Stephens, burial 1910, New Albany') and his wife ('Filinda Jones Stephens, 1832-1888'); his son Harry was buried "
                "there in 1957 (E0237)."),
      "quote": "PLACE OF BURIAL OR REMOVAL Fairview · DATE OF BURIAL Oct 7 [19]10 · UNDERTAKER [S]ellick Bros[?] · No. OF LICENSE 118[4] · ADDRESS New Albany · WAS THE BODY EMBALMED? Yes",
      "read_by": READ_338})
    new.append({"event_id": nid("hh1880_44"), "type": "household", "person_ahn": 44, "person_name": W44,
      "date": "1880-06", "date_precision": "month", "place": "New Albany, Floyd County, Indiana (Lower Seventh Street, dwelling 91, family 108)",
      "source_ids": [IMG296], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself, which is the record of the household.",
      "basis": ("1880 census, New Albany, Lower Seventh Street, dwelling 91, family 108: 'W. H. Sr', head, male, 50, superintendent of a "
                "rolling mill, born England, parents born England; wife Filinda 47 keeping house; children W. S. [U. S. Grant] 16, C. [P.] 13, "
                "Bessie 10, Harry 8. The household lines were engine-read in full-width bands on 4 Sep 2026 (E0240, controls passed); this "
                "event registers them on his own card, which carried no event of its own until today."),
      "quote": "Stephen[s] 21/108 - W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House; W. S. Son M 16 Man R. Mill; C. J. 12; Bessie Dau F 10; Harry M 8",
      "read_by": READ_296})
    new.append({"event_id": nid("hh1880_45"), "type": "household", "person_ahn": 45, "person_name": F45,
      "date": "1880-06", "date_precision": "month", "place": "New Albany, Floyd County, Indiana (Lower Seventh Street, dwelling 91, family 108)",
      "source_ids": [IMG296], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself.",
      "basis": ("1880 census, New Albany, dwelling 91, family 108: 'Filinda', wife, female, 47, keeping house, in W. H. Stephens Sr's household "
                "with Harry 8 (E0240 band reads, controls passed). Her only enumeration by name in this record; her card carried no event of "
                "its own until today. Born Ohio per the 1880 index read (E0245 basis); the birthplace column is read from the same band."),
      "quote": "Stephen[s] 21/108 - W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House",
      "read_by": READ_296})
    new.append({"event_id": nid("death45"), "type": "death", "person_ahn": 45, "person_name": F45,
      "date": "1888-01-15", "date_precision": "day", "place": "New Albany, Floyd County, Indiana",
      "source_ids": [FSDEATH45, IMG338], "confidence": "PROBABLE",
      "basis": ("FamilySearch's Indiana Death Index, 1882-1920 (the WPA index of the New Albany City Health Office register, book CH-15 p. 90): "
                "Felinda Stephens, female, white, 55, died 15 Jan 1888, New Albany. Identity: Felinda, 47 in June 1880 (image 296), is 55 in "
                "Jan 1888 within the usual year; the given name is rare and the city is hers; her husband is 'Widowed' on his 1910 certificate "
                "(image 338). PROBABLE: the register page itself is not imaged online (the source is image-pending) and the index carries no "
                "parents or informant. Find a Grave's index (compiled) has 'Filinda Jones Stephens, 1832-1888, Fairview Cemetery, New Albany'."),
      "quote": "Indiana Death Index: Felinda Stephens | Female | 55 yr | W | Death | 15 Jan 1888 | New Albany, Indiana | book CH-15 page 90 | City Health Office, New Albany  ||  1910 certificate: Widowed · NAME OF HUSBAND OR WIFE Phelinda Stephens",
      "read_by": "Index transcription (FamilySearch VZ7V-MCJ), NO MAGNIFICATION POSSIBLE - the register is not imaged online. " + READ_338})
    new.append({"event_id": nid("attr88"), "type": "attribute", "person_ahn": 88, "person_name": "Thomas Stephens",
      "date": "1910-10-05", "date_precision": "day", "place": "England (birthplace as stated on his son's certificate)",
      "source_ids": [IMG338], "confidence": "PROBABLE",
      "basis": ("NAME OF FATHER 'Thomas Stephens', BIRTHPLACE OF FATHER 'England' on his son William H. Stephens's 1910 death certificate, "
                "informant the grandson Grant Stephens - an informant's statement about a parent: PROBABLE. It is the only record of him."),
      "quote": "NAME OF FATHER Thomas Stephens · BIRTHPLACE OF FATHER England",
      "read_by": READ_338})
    new.append({"event_id": nid("attr89"), "type": "attribute", "person_ahn": 89, "person_name": "Elizabeth James",
      "date": "1910-10-05", "date_precision": "day", "place": "England (birthplace as stated on her son's certificate)",
      "source_ids": [IMG338], "confidence": "PROBABLE",
      "basis": ("MAIDEN NAME OF MOTHER 'Elizabeth [J]ames', BIRTHPLACE OF MOTHER 'England' on her son William H. Stephens's 1910 death "
                "certificate, informant the grandson Grant Stephens: PROBABLE - an informant's statement, and the surname is faint on the paper: "
                "read James by the orchestrator at 3x and by Ancestry's indexer, left unresolvable by the blind reader who passed controls. It is "
                "the only record of her; the name James is carried PROBABLE until a second record gives it."),
      "quote": "MAIDEN NAME OF MOTHER Elizabeth [J]ames · BIRTHPLACE OF MOTHER England",
      "read_by": READ_338})
    new.append({"event_id": nid("marriage94"), "type": "marriage", "person_ahn": 94, "person_name": "Jacob Graves",
      "date": "1850-09-07", "date_precision": "day", "place": "Davie County, North Carolina",
      "source_ids": [IMG340, IMG341], "confidence": "CONFIRMED",
      "spouse": "Perlina P. (Casey) Graves", "spouse_ahn": 95, "spouse_name": "Patience Casey",
      "single_source_reason": ("The male and female indexed registers are two sheets of one county index compiled from the marriage bonds - one "
                               "witness. The bond itself (FamilySearch, North Carolina County Marriages 1762-1979) is the corroboration owed."),
      "basis": ("Davie County's typed Male Indexed Register of Marriages: '9 7 1850 | Graves Jacob | Casey Patience' (image 340); the Female "
                "Indexed Register, sheet 13: '9 7 1850 | Casey Patience | Graves Jacob (X) | Witnesses Nathan Graves (X), C Harbin' (image "
                "341) - Jacob and the bondsman Nathan Graves signed by mark; C. Harbin was the clerk. Identity: the Jacob Graves of ahn 94 is "
                "the Jacob, 22, enumerated two days earlier (5 Sep 1850) in George W. Graves's Davie County household (image 339), and the "
                "Jacob, 32, of the 1860 Chinquepin household with Perlina P and the children (image 330) - the marriage falls where the "
                "first child George W (9 in 1860) requires. The bride's given name here, Patience, against Perlina P. on the 1860 sheet and "
                "the 1913 index, is conflict C055."),
      "quote": "9 7 1850 Graves Jacob / Casey Patience  ||  9 7 1850 Casey Patience / Graves Jacob (X) · Witnesses Nathan Graves (X) / C Harbin",
      "read_by": READ_34X,
      "note": "The bondsman Nathan Graves (married Rebecca Booe 27 Nov 1844, same sheet) is a probable brother - a lead for 188/189, not a link."})
    new.append({"event_id": nid("marriage95"), "type": "marriage", "person_ahn": 95, "person_name": "Perlina P. (Casey) Graves (Patience Casey in the county register)",
      "date": "1850-09-07", "date_precision": "day", "place": "Davie County, North Carolina",
      "source_ids": [IMG341, IMG340], "confidence": "CONFIRMED",
      "spouse": "Jacob Graves", "spouse_ahn": 94, "spouse_name": "Jacob Graves",
      "single_source_reason": "The two register sheets are one county index compiled from the bonds - one witness; the bond is the corroboration owed.",
      "basis": ("Female Indexed Register of Marriages, Davie County, sheet 13: 'Casey Patience / Graves Jacob (X)', 7 Sep 1850, witnesses Nathan "
                "Graves (X) and C Harbin (image 341); Male register: 'Graves Jacob / Casey Patience' (image 340). Identity: the wife of Jacob "
                "Graves, mother of Margaret E (E0269) - the same marriage the 1860 household implies (first child born c. 1851). Her given name "
                "is PATIENCE on the register and PERLINA P. on the 1860 census and her daughter's 1913 marriage record: conflict C055; the "
                "surname CASEY, until now on the 1913 index alone (E0287), is now on the county register as well."),
      "quote": "9 7 1850 Casey Patience / Graves Jacob (X) · Witnesses Nathan Graves (X) / C Harbin  ||  9 7 1850 Graves Jacob / Casey Patience",
      "read_by": READ_34X})
    new.append({"event_id": nid("hh1850_94"), "type": "household", "person_ahn": 94, "person_name": "Jacob Graves",
      "date": "1850-09-05", "date_precision": "day", "place": "Davie County, North Carolina (dwelling 555, family 555)",
      "source_ids": [IMG339], "confidence": "CONFIRMED",
      "single_source_reason": "One census sheet: a single witness, the enumeration itself, which is the record of the household.",
      "basis": ("1850 census, Davie County, N.C., enumerated 5 Sep 1850, dwelling 555, family 555, line 18: Jacob [Graves], 22, male, farmer "
                "[ditto], born Davie County [ditto], in the household of George W. Graves, 50, farmer, real estate 250, born Davie County, and "
                "Margaret, 56, born Davie County. Identity: aged 22 in Sep 1850 and 32 in Jun 1860 (image 330) - one man; married two days "
                "later (E_MARRIAGE94). George W. and Margaret Graves are of his parents' generation and Jacob named his first son George W.; "
                "a census states no relationship, so they are a LEAD for slots 188/189 (PROBABLE, not extended) - George W. Graves's estate "
                "or will is the determinate record."),
      "quote": "555 555 George W. Graves 50 M Farmer 250 Davie County / Margaret 56 F [ditto] / Jacob 22 M [ditto] [ditto]",
      "read_by": READ_339,
      "note": "LEAD, NOT A LINK: George W. Graves (b. ~1800) and Margaret (b. ~1794), candidates for 188/189."})
    repl = {"E_PARENTAGE44": E["parentage44"], "E_ATTR89": E["attr89"], "E_HH1880_44": E["hh1880_44"], "E_HH1880_45": E["hh1880_45"], "E_DEATH45": E["death45"],
            "E_MARRIAGE94": E["marriage94"]}
    def fix(o):
        if isinstance(o, str):
            for k, v in repl.items(): o = o.replace(k, v)
            return o
        if isinstance(o, list): return [fix(x) for x in o]
        if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
        return o
    new = fix(new)
    # E0245's basis said the ahn 44/45 links rested on the 1880 household + SS-5; note the corroboration
    e245 = next(e for e in ev if e["event_id"] == "E0245")
    e245["note"] = (e245.get("note") or "") + (f" | 5 SEP 2026 (afternoon): the couple is corroborated by William's own 1910 certificate "
                                                 f"(image 338: widowed, wife 'Phelinda Stephens'; {E['marital44']}), and William's parents are "
                                                 f"now on the chart from the same paper ({E['parentage44']}).")
    ev += new
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("events written:", ", ".join(f"{k}={v}" for k, v in E.items()))
    p = os.path.join(REC, "persons.json"); ps = fix(json.load(open(p, encoding="utf-8")))
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # ---- readings.json (rule 22)
    crop.record(IMG338, fr(IMG338, 1900, 730, 3650, 840), 2, "William H. Stephens", E["death44"] + "-fullname", note="FULL NAME, handwritten; engine target m338-fullname.")
    crop.record(IMG338, fr(IMG338, 1100, 180, 3800, 700), 1.2, "Floyd / New Albany / New Albany, No. 1742 Shelby St. / Registered No. 5157 [faint] / 456", E["death44"] + "-place", note="PLACE OF DEATH block and registration number.")
    crop.record(IMG338, fr(IMG338, 2450, 850, 3900, 1450), 1.5, "Oct [5] 1910 / Sept 20 1910 to Oct 4 1910 / Oct [3] 1910 / 11:20", E["death44"] + "-deathdate", note="DATE OF DEATH and attendance; the day digit is faint (C056).")
    crop.record(IMG338, fr(IMG338, 1450, 1035, 2450, 1330), 2, "January 11 1829 / 81 8 23", E["birth44"] + "-dob-age", note="DATE OF BIRTH and AGE; engine target m338-dob.")
    crop.record(IMG338, fr(IMG338, 1350, 1600, 2500, 2210), 1.6, "England / Thomas Stephens / England / Elizabeth [J]ames / England", E["parentage44"] + "-parents", note="BIRTHPLACE OF DECEASED, FATHER, MOTHER fields; engine targets m338-father-name, m338-mother-name.")
    crop.record(IMG338, fr(IMG338, 1500, 1350, 2500, 1580), 2, "Widowed / Phelinda Stephens", E["marital44"] + "-marital", note="Marital status and NAME OF HUSBAND OR WIFE; engine target m338-wife-name.")
    crop.record(IMG338, fr(IMG338, 1350, 2200, 2500, 2330), 2, "Iron [W/R]o[rk/ll]er", E["occ44"] + "-occupation", note="OCCUPATION OF DECEASED; engine target m338-occupation.")
    crop.record(IMG338, fr(IMG338, 2450, 2400, 3900, 2950), 1.5, "Fairview / Oct 7 [19]10 / [S]ellick Bros[?] / 118[4] / New Albany / Yes", E["burial44"] + "-burial", note="Burial block, faint.")
    crop.record(IMG338, fr(IMG338, 1100, 2330, 2500, 2700), 1.5, "Grant Stephens / New Albany", E["death44"] + "-informant", note="Informant and address.")
    crop.record(IMG296, [0.0, 0.7999131944444444, 1.0, 1.0], 1, "Stephen[s] 21/108 - W. H. Sr M 50 Supt Roll Mill Eng/Eng/Eng; Filinda Wife F 47 Keeping House; W. S. Son M 16 Man R. Mill; C. J. 12; Bessie Dau F 10; Harry M 8", E["hh1880_44"] + "-household", note="Bottom fifth of the 1880 page (the E0240 band); engine targets s1880-band4 (sonnet) and s1880-band4-decisive (opus), controls passed 4 Sep 2026.")
    crop.record(IMG296, [0.0, 0.7999131944444444, 1.0, 1.0], 1, "Filinda Wife F 47 Keeping House", E["hh1880_45"] + "-household", note="The same band, Filinda's line.")
    crop.record(IMG339, fr(IMG339, 300, 1850, 3618, 2110), 0.9, "555 555 George W. Graves 50 M Farmer 250 Davie County / Margaret 56 F [ditto] / Jacob 22 M [ditto] [ditto]", E["hh1850_94"] + "-lines16-18", note="Lines 16-18 of the 1850 Davie County sheet.")
    crop.record(IMG339, fr(IMG339, 300, 60, 3618, 300), 0.6, "Davie / North Carolina / 5th September 1850 / Burgess Gaither / 82 / 411", E["hh1850_94"] + "-header", note="Sheet header.")
    crop.record(IMG340, fr(IMG340, 400, 4100, 2200, 4280), 1, "9 7 1850 Graves Jacob / Casey Patience", E["marriage94"] + "-entry", note="The Graves/Casey line of the male register.")
    crop.record(IMG341, fr(IMG341, 500, 1090, 3900, 1270), 1, "9 7 1850 Casey Patience / Graves Jacob (X) / Nathan Graves (X) / C Harbin", E["marriage95"] + "-entry", note="The Casey/Graves lines of the female register, with the witnesses column.")
    print("readings: 15 crops registered")

    # ---- conflicts.json: C055 (Patience / Perlina), C056 (4 / 5 Oct 1910)
    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    nums = [int(c["conflict_id"][1:]) for c in cf if re.fullmatch(r"C\d+", c.get("conflict_id") or "")]
    c55 = f"C{max(nums)+1:03d}"; c56 = f"C{max(nums)+2:03d}"
    cf.append({
      "conflict_id": c55, "status": "OPEN", "severity": "low", "subject_ahn": 95, "subject_name": "Perlina P. (Casey) Graves",
      "question": "Was Jacob Graves's wife named Patience Casey (the 1850 county marriage register) or Perlina P. (the 1860 census and her daughter's 1913 marriage record)?",
      "positions": [
        {"claim": "Patience", "support": "Davie County's male and female indexed registers of marriages: Graves Jacob x Casey Patience, 7 Sep 1850 (images 340, 341).", "type": "record (county register index compiled from the bond)"},
        {"claim": "Perlina P.", "support": "1860 census, Chinquepin Dist., Davie Co.: 'Perlina P', 26, in Jacob's household (image 330); her daughter Margaret's 1913 marriage record (index XF7P-D1Y): mother 'Perlina P Casey'; the 1870 census gives an unresolved '[P/E/C]..lina' (image 331).", "type": "records (census enumeration; marriage record index)"}],
      "evidence": [IMG340, IMG341, "media/330_1860_census_Chinquepin_Davie_NC_p52_Graves_hh391.jpg"],
      "note": "Both may be right: 'Perlina Patience Casey' would give the P. of 'Perlina P'. Not forced; the card keeps the form her daughter's own record gives.",
      "resolves_if": "The original marriage bond (FamilySearch 'North Carolina, County Marriages, 1762-1979', Davie Co., 1850); her own death record (Madison Co., Ind., after 1870); a Casey household in the 1850 census of Davie Co. with a Patience or Perlina of the right age.",
      "opened": "2026-09-05"})
    cf.append({
      "conflict_id": c56, "status": "OPEN", "severity": "low", "subject_ahn": 44, "subject_name": "William H. Stephens",
      "question": "Did William H. Stephens die on 4 or 5 October 1910?",
      "positions": [
        {"claim": "5 Oct 1910", "support": "His death certificate (image 338): DATE OF DEATH 'Oct [5] 1910' - the day digit is faint; Ancestry's indexer also read 5; the physician attended 'to Oct 4 1910'.", "type": "record (the certificate, faint digit)"},
        {"claim": "4 Oct 1910", "support": "FamilySearch's Indiana Death Index, 1882-1920 (the city health office's WPA card): William H. Stephens, died 4 October 1910, New Albany.", "type": "index of the city register"}],
      "evidence": [IMG338],
      "note": "The certificate's age at death (81 y 8 m 23 d from 11 Jan 1829) is exact for 4 Oct and one day short for 5 Oct - which favours the 4th. Carried PROBABLE to the day (" + E["death44"] + ").",
      "resolves_if": "A blind read of the day digit at higher magnification; the Fairview Cemetery interment record; the New Albany newspaper obituary (Newspapers.com index: 'William H. Stephens Sr.').",
      "opened": "2026-09-05"})
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts:", c55, c56, "opened")

if __name__ == "__main__":
    main()
