# -*- coding: utf-8 -*-
"""5 Sep 2026, evening: VERIFIER PASS on media/338-341 folded in (after scratch/n2/record_n2c.py, job_061), plus the gate's two
failures on job_061 and the engine's late blind reads.

VERIFIER (a fresh opus subagent, blind to the drafting, re-read the four images at 4x-14x). Adopted: the 1910 certificate's
day-of-death digit is NOT readable (the death is carried to the month, C056 stays open); the cause is '[C/K]atarrhal Pneumonia',
not 'Lobar'; 'last saw alive Oct 2'; the registered number and the hour are illegible; the street number is 17[2/4]2; the
mother's maiden surname carries no legible letter but a terminal s ('James' is Ancestry's index reading only) - the person
becomes 'Elizabeth [James]'; the occupation's second word is illegible; the Davie County register sheets give 7 Sep 1850 as DATE
ISSUED with the DATE MARRIED line blank, so the marriage events become marriage-bond events; 'No. 96' is the Cott key-table
number, not a sheet number; Margaret Graves's 1850 line carries a col. 13 mark too.

ENGINE (job_060, blind controlled reads, claude-opus, controls passed): DOB read 'January 11, 1819' - contradicted by the
certificate's own AGE line (81 years) and the 1880 census (50), and by the orchestrator's 5x re-read of the third digit (it has
the foot of this clerk's 2; the two 1s are plain strokes): 1829 stands, the dissent is recorded. Wife read 'Melinda S[...]' -
agrees on -elinda and an S surname; orchestrator and verifier read 'Phelinda Stephens'. Occupation 'unresolvable'.

GATE (job_061): media/339's transcription had 13% OCR agreement because it carried only the handwriting; the sheet's PRINTED
headings are added (tested against the laptop's tesseract, job_062: 27%). arith.py read the street number 1742 in the death
quote as a year (1742-1910 = 168 years); the verifier's 17[2/4]2 removes it.

Record edits ONLY in record/."""
import json, os, sys
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")
IMG338 = "media/338_Stephens_William_H_1910_Indiana_death_certificate.jpg"
IMG339 = "media/339_1850_census_Davie_NC_p82_Graves_hh555.jpg"
IMG340 = "media/340_1850_Davie_NC_male_marriage_register_index_Graves_Casey.jpg"
IMG341 = "media/341_1850_Davie_NC_marriage_record_Graves_Casey_b.jpg"
W338, H338 = 4417.0, 2953.0
W339, H339 = 3618.0, 4262.0
def fr338(x0, y0, x1, y1): return [round(x0/W338, 4), round(y0/H338, 4), round(x1/W338, 4), round(y1/H338, 4)]
def fr339(x0, y0, x1, y1): return [round(x0/W339, 4), round(y0/H339, 4), round(x1/W339, 4), round(y1/H339, 4)]
VER = ("Independent verifier pass (fresh opus subagent, 5 Sep 2026, blind to the drafting): re-read every field at 4x-14x against "
       "same-page exemplars; its findings are folded into the source's verified_against_image and into this event; re-verified.")
OLD_ADDR, NEW_ADDR = "1742 Shelby", "17[2/4]2 Shelby"

def sub(obj, key, old, new):
    v = obj.get(key) or ""
    if old not in v:
        raise SystemExit(f"fix: {obj.get('id') or obj.get('event_id') or obj.get('conflict_id')} {key}: {old[:70]!r} not found")
    obj[key] = v.replace(old, new)

def main():
    # ---- events.json
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    death44 = next(e for e in ev if e["type"] == "death" and e.get("person_ahn") == 44 and str(e["date"]).startswith("1910"))
    birth44 = next(e for e in ev if e["type"] == "birth" and e.get("person_ahn") == 44)
    par44 = next(e for e in ev if e["type"] == "parentage" and e.get("person_ahn") == 44)
    marital44 = next(e for e in ev if e["type"] == "marital_history" and e.get("person_ahn") == 44)
    occ44 = next(e for e in ev if e["type"] == "attribute" and e.get("person_ahn") == 44 and "OCCUPATION" in e["quote"])
    attr89 = next(e for e in ev if e.get("person_ahn") == 89)
    attr88 = next(e for e in ev if e.get("person_ahn") == 88)
    mar94 = next(e for e in ev if e["type"] == "marriage" and e.get("person_ahn") == 94 and e["date"] == "1850-09-07")
    mar95 = next(e for e in ev if e["type"] == "marriage" and e.get("person_ahn") == 95 and e["date"] == "1850-09-07")
    hh94 = next(e for e in ev if e["type"] == "household" and e.get("person_ahn") == 94 and e["date"] == "1850-09-05")
    first = int(death44["event_id"][1:])
    batch = [e for e in ev if int(e["event_id"][1:]) >= first]
    assert len(batch) == 14, len(batch)
    for e in batch:
        e["read_by"] = (e.get("read_by") or "") + " " + VER
        # the record date of every event drawn from the certificate: the day digit is not readable
        if e.get("date") == "1910-10-05":
            e["date"] = "1910-10"; e["date_precision"] = "month"
        # the street number, wherever the identity paragraph repeats it
        for k in ("basis", "note", "quote", "place"):
            if OLD_ADDR in (e.get(k) or ""):
                e[k] = e[k].replace(OLD_ADDR, NEW_ADDR)
    assert not any(OLD_ADDR in json.dumps(e, ensure_ascii=False) for e in batch)

    # death44
    death44["place"] = "17[2/4]2 Shelby Street, New Albany, Floyd County, Indiana"
    death44["quote"] = ("FULL NAME William H. Stephens · County of Floyd · Township of New Albany · City of New Albany, No. 17[2/4]2 Shelby St. · "
                        "DATE OF DEATH Oct [?] 1910 · attended deceased from Sept 20 1910 to Oct 4 1910 · last saw h[im] alive on Oct 2 1910 · "
                        "death occurred, on the date stated above, at [??] [A]M · [C/K]atarrhal Pneumonia complicating Bronchial Asthma · Chronic Cystitis")
    assert "IDENTITY" in death44["basis"], "death44 basis lacks the IDENTITY paragraph"
    identity_tail = "IDENTITY" + death44["basis"].split("IDENTITY", 1)[1]
    death44["basis"] = ("His own certificate: William H. Stephens died at 17[2/4]2 Shelby St., New Albany, in October 1910; the physician attended him "
                        "from Sept 20 to Oct 4 1910, last saw him alive on Oct 2, and certifies death 'on the date stated above'. THE DAY: the DATE OF "
                        "DEATH day digit is a single faded stroke that neither the orchestrator's re-read nor the blind verifier can resolve (it matches "
                        "neither this clerk's 4 nor his 2 cleanly, and the certificate holds no 5 to compare); Ancestry's indexer read 5, FamilySearch's "
                        "Indiana Death Index (the city health office's WPA card) has 4 Oct 1910, and the certificate's own age at death (81 y 8 m 23 d from "
                        "11 Jan 1829) is exact for 4 Oct. Carried to the MONTH; conflict C056 holds the day. " + identity_tail)
    death44["note"] = ("FIRST DOCUMENT OF HIS OWN ON THIS CARD (it carried only the 1880 household and his son's SS-5). C056 tracks the day (4 or 5 Oct). "
                       "Quote corrected after the verifier pass (cause of death Katarrhal, not Lobar; last seen Oct 2, not 3; the hour and the day digit "
                       "illegible; street number 17[2/4]2); re-verified on the image.")

    # birth44: the engine's dissent on the year
    sub(birth44, "basis", "Arithmetic: 11 Jan 1829 to 5 Oct 1910 is 81 y 8 m 24 d; the certificate states 81 y 8 m 23 d (a day apart; to 4 Oct it would be exact).",
        "Arithmetic: 11 Jan 1829 to 4 Oct 1910 is exactly 81 y 8 m 23 d, which is what the certificate states (to 5 Oct it would be a day short - C056). "
        "THE YEAR: the orchestrator and the independent verifier both read 1829; the blind engine reader (claude-opus, controls passed, target m338-dob) "
        "read 'January 11, 1819'. Its 1819 is contradicted by the certificate's own AGE line (81 years, not 91), by the 1880 census (50 in 1880), and by the "
        "orchestrator's 5x re-read of the third digit, which carries the foot of this clerk's 2 where the two 1s of the day are plain strokes. 1829 stands; the "
        "dissent is recorded here and in the source's verified_against_image.")
    birth44["note"] = (birth44.get("note") or "") + " Blind engine read of the year (1819) dissents from two readers and the certificate's own age; 1829 kept, dissent recorded."
    birth44["note"] = birth44["note"].strip()

    # parentage44
    par44["parents"] = ["Thomas Stephens", "Elizabeth [James]"]
    sub(par44, "quote", "MAIDEN NAME OF MOTHER Elizabeth [J]ames", "MAIDEN NAME OF MOTHER Elizabeth [surname illegible: written at x-height, terminal s; 'James' per Ancestry's index]")
    sub(par44, "basis", "MAIDEN NAME OF MOTHER 'Elizabeth [J]ames', BIRTHPLACE OF MOTHER 'England'.", "MAIDEN NAME OF MOTHER 'Elizabeth [surname illegible]', BIRTHPLACE OF MOTHER 'England'.")
    sub(par44, "basis", "The mother read 'Elizabeth [J]ames' by the orchestrator (the surname faint) and 'Elizabeth James' by Ancestry's indexer; the blind reader (claude-opus, controls passed) read 'Elizabeth' and left the surname unresolvable.",
        "The mother read 'Elizabeth [J]ames' by the orchestrator at first (the surname faint) and 'Elizabeth James' by Ancestry's indexer; the blind reader (claude-opus, controls passed) read 'Elizabeth' and left the surname unresolvable; the verifier found the surname written entirely at x-height with no legible letter but a terminal s - no J and no A visible. The surname is therefore ILLEGIBLE on the image and 'James' is the indexer's reading alone.")
    sub(par44, "basis", "while the maiden surname JAMES is the orchestrator's and the indexer's reading and is graded PROBABLE as an attribute", "while the maiden surname 'James' is Ancestry's index reading of an illegible word and is carried in brackets, PROBABLE at best, as an attribute")
    sub(par44, "basis", "the stroke it took for an initial H is, in the orchestrator's view, the S-t of Stephens as this clerk forms it (compare 'Phelinda Stephens' two lines above)",
        "the stroke it took for an initial H is the disjoined capital S of Stephens as this clerk forms it - the verifier compared it with the S of 'Stephens' on the FULL NAME line, where two glyphs stand between 'William' and 'tephens' (the initial and the S) against one on the father's line: NO middle initial")
    par44["note"] = (par44.get("note") or "") + " Quote corrected after the verifier pass (the mother's surname illegible); re-verified on the image."
    sub(par44, "note", "ahn 89 Elizabeth James, both born England", "ahn 89 Elizabeth [James], both born England")

    # marital44: the engine's read of the wife's name
    sub(marital44, "basis", "Two records, one marriage; her death in Jan 1888",
        "The wife's name was controlled-read blind (engine target m338-wife-name, claude-opus, controls passed): 'Melinda S[t?]it[l?]e[y?]' - the reader "
        "agreed on '-elinda' and a capital-S surname of about six letters and left the rest unresolved; the orchestrator and the independent verifier both read "
        "'Phelinda Stephens' (the initial a looped P, the surname the clerk's 'Stephens' as on the FULL NAME line). Two records, one marriage; her death in Jan 1888")
    marital44["note"] = ((marital44.get("note") or "") + " Blind engine read of the wife's name ('Melinda S...') recorded as a partial dissent; 'Phelinda Stephens' kept on two readers.").strip()

    # occupation
    sub(occ44, "quote", "OCCUPATION OF DECEASED Iron [W/R]o[rk/ll]er", "OCCUPATION OF DECEASED Iron [second word illegible: buried in the printed rule]")
    occ44["basis"] = ("OCCUPATION OF DECEASED: the first word reads 'Iron' (orchestrator; the verifier: plausible); the second word sits on the heavy "
                      "printed rule and only its ascender tops survive - illegible to the orchestrator's re-read and to the verifier (the orchestrator's "
                      "first reading '[W/R]o[rk/ll]er' is withdrawn), and the blind engine reader (claude-opus, controls passed, target m338-occupation) "
                      "returned 'unresolvable' for the field. The 1880 census has him 'Supt Roll Mill' (image 296) and his son Harry was a 'catcher "
                      "rolling mill' in 1900 (E0238): an iron-mill man. PROBABLE.")
    occ44["note"] = (occ44.get("note") or "") + " Quote corrected after the verifier pass (second word illegible); re-verified on the image."
    occ44["note"] = occ44["note"].strip()

    # the parents' own attribute events
    sub(attr89, "quote", "MAIDEN NAME OF MOTHER Elizabeth [J]ames", "MAIDEN NAME OF MOTHER Elizabeth [surname illegible; 'James' per Ancestry's index]")
    attr89["person_name"] = "Elizabeth [James]"
    attr89["basis"] = ("MAIDEN NAME OF MOTHER 'Elizabeth [surname illegible]', BIRTHPLACE OF MOTHER 'England' on her son William H. Stephens's 1910 death "
                       "certificate, informant the grandson Grant Stephens. The surname is written at x-height with no letter legible but a terminal s: the "
                       "orchestrator first read '[J]ames', Ancestry's indexer 'James', the blind reader who passed controls left it unresolvable, the verifier "
                       "found no J and no A. 'James' is therefore the INDEXER'S reading of an illegible word and is carried in brackets - PROBABLE at best; "
                       "the given name Elizabeth and the birthplace England are the informant's statements (PROBABLE). It is the only record of her.")
    attr89["note"] = ((attr89.get("note") or "") + " Quote corrected after the verifier pass (surname illegible); re-verified on the image.").strip()
    sub(attr88, "basis", "NAME OF FATHER 'Thomas Stephens', BIRTHPLACE OF FATHER 'England'", "NAME OF FATHER 'Thomas Stephens' (no middle initial: the verifier compared the disputed stroke with the clerk's S), BIRTHPLACE OF FATHER 'England'")

    # the Davie County register: a bond issued, no date of marriage
    for e in (mar94, mar95):
        e["type"] = "marriage_bond"
        e["note"] = ((e.get("note") or "") + (" TYPE CORRECTED after the verifier pass: on both register sheets 7 Sep 1850 is typed on the first line of the "
                                               "two-line entry, which the printed header designates '1. DATE ISSUED'; the '2. DATE MARRIED' line is blank (neighbouring "
                                               "entries on the female sheet carry both dates). So the sheets record the BOND/LICENCE ISSUED on 7 Sep 1850 and no date "
                                               "of marriage and no officiant; the marriage followed the bond. Carried as a marriage-bond event dated by the issue.")).strip()
    sub(mar94, "basis", "Davie County's typed Male Indexed Register of Marriages: '9 7 1850 | Graves Jacob | Casey Patience' (image 340);", "Davie County's typed Male Indexed Register of Marriages: '9 7 1850 [DATE ISSUED] | Graves Jacob | Casey Patience', the DATE MARRIED line blank (image 340);")
    sub(mar95, "basis", "'Casey Patience / Graves Jacob (X)', 7 Sep 1850, witnesses", "'Casey Patience / Graves Jacob (X)', bond issued 7 Sep 1850 (the DATE MARRIED line blank), witnesses")
    sub(hh94, "quote", "Margaret 56 F [ditto] /", "Margaret 56 F [ditto] [cols. 12 and 13 marked] /")
    hh94["note"] = ((hh94.get("note") or "") + " Quote corrected after the verifier pass (Margaret's line carries marks in columns 12 and 13); re-verified on the image.").strip()
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("events: verifier corrections applied to", death44["event_id"], "-", batch[-1]["event_id"])

    # ---- persons.json
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    p89 = next(x for x in ps if x.get("ahn") == [89]); p89["name"] = "Elizabeth [James]"
    p89["notes"].append("5 SEP 2026, VERIFIER PASS: the surname on the certificate is written at x-height with no legible letter but a terminal s - no J, no A. "
                        "'James' is Ancestry's index reading of an illegible word; the card carries it in brackets until a second record gives her name.")
    p88 = next(x for x in ps if x.get("ahn") == [88])
    p88["notes"].append("5 SEP 2026, VERIFIER PASS: no middle initial - the stroke the blind reader took for an H is the clerk's disjoined capital S, "
                        "compared with the S of 'Stephens' on the FULL NAME line.")
    p44 = next(x for x in ps if x.get("ahn") == [44])
    p44["life_string"] = "11 Jan 1829 England - Oct 1910 New Albany, Ind. (the day, 4 or 5, unresolved: C056)"
    p44["notes"] = [n.replace("died Oct [5] 1910 at 1742 Shelby St., New Albany", "died in Oct 1910 (the day digit unreadable; 4 per the city's death index, 5 per Ancestry's indexer - C056) at 17[2/4]2 Shelby St., New Albany")
                     .replace(OLD_ADDR, NEW_ADDR) for n in p44["notes"]]
    p44["notes"].append("5 SEP 2026, VERIFIER PASS (fresh reader, blind): confirmed 11 Jan 1829, 81 y 8 m 23 d, Widowed, Phelinda Stephens, England x3, Thomas Stephens WITHOUT a middle "
                        "initial, Grant Stephens, Oct 4 attendance, Fairview, Oct 7 1910; corrected the cause to [C/K]atarrhal Pneumonia, 'last saw alive' to Oct 2, and found the "
                        "day of death, the registered number, the hour, the mother's surname and the occupation's second word illegible. The blind engine reads (job_060) "
                        "dissented on the birth year (1819 - ruled out by the certificate's own age line and the 1880 census) and read the wife as 'Melinda S...' (partial).")
    for a in (94, 95):
        pa = next(x for x in ps if x.get("ahn") == [a])
        pa["notes"] = [n.replace("married PATIENCE CASEY on 7 Sep 1850 in Davie County", "took out the bond to marry PATIENCE CASEY on 7 Sep 1850 in Davie County (DATE ISSUED; the date-married line is blank)")
                         .replace("married Jacob Graves 7 Sep 1850, Davie County", "bonded to marry Jacob Graves 7 Sep 1850, Davie County") for n in pa["notes"]]
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 89 renamed Elizabeth [James]; 44/88/94/95 notes")

    # ---- sources.json
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    S = {s["id"]: s for s in src}
    s = S[IMG338]
    s["caption"] = ("CAPTURED 5 Sep 2026 (afternoon session, lane A; full-resolution tile capture, 4417x2953) · WILLIAM H. STEPHENS'S OWN DEATH "
                    "CERTIFICATE - the chart's ahn 44, Harry Stephens's father. Indiana State Board of Health; Registered No. illegible (three faint ink "
                    "groups, only the final 7 legible); a 3-digit stamp 4[5/6]6 at top right; County of Floyd, Township of New Albany, City of New Albany, "
                    "No. 17[2/4]2 Shelby St. (the third digit matches this clerk's 2 as readily as his 4); FULL NAME William H. Stephens (the initial "
                    "consistent with H); Male, White; DATE OF BIRTH January 11 1829; AGE 81 years 8 months 23 days; Widowed; NAME OF HUSBAND OR WIFE "
                    "Phelinda Stephens; BIRTHPLACE OF DECEASED England; NAME OF FATHER Thomas Stephens (no middle initial - the disputed stroke is the "
                    "clerk's disjoined capital S); BIRTHPLACE OF FATHER England; MAIDEN NAME OF MOTHER Elizabeth [surname illegible: written at x-height, "
                    "a terminal s; Ancestry's indexer read James]; BIRTHPLACE OF MOTHER England; OCCUPATION Iron [second word illegible, buried in the "
                    "printed rule]; informant Grant Stephens, New Albany; Health Officer Geo. C. Sh[...] M.D., New Albany, Ind.; DATE OF DEATH Oct [?] "
                    "1910 - the day digit a single faded stroke that will not resolve (Ancestry's indexer 5; FamilySearch's Indiana Death Index 4; the "
                    "age at death is exact for the 4th - conflict C056); attended Sept 20 1910 to Oct 4 1910, last saw alive Oct 2 1910, death 'on the "
                    "date stated above' at [illegible] [A]M; cause [C/K]atarrhal Pneumonia complicating Bronchial Asthma, duration 10; contributory "
                    "Chronic Cystitis; signed Wm. [?]ilgore M.D., New Albany Ind.; PLACE OF BURIAL Fairview [Cemetery], Oct 7 [19]10; undertaker "
                    "[S]ellick Bros[?] (not letter-legible), license 118[?], New Albany; embalmed Yes. Handwritten throughout in one faint hand; names "
                    "transcribed AS READ, the unreadable marked.")
    s["transcription"] = ("Indiana State Board of Health CERTIFICATE OF DEATH · [SEE OTHER SIDE stamp] · [stamp 4[5/6]6 top right] · PLACE OF DEATH County of "
                          "Floyd · Township of New Albany · Village of [blank] · City of New Albany, No. 17[2/4]2 Shelby St. · Registered No. [illegible; final "
                          "digit 7] · FULL NAME William H. Stephens · SEX Male · COLOR White · DATE OF BIRTH January 11 1829 · AGE 81 years 8 months 23 days · "
                          "SINGLE, MARRIED, WIDOWED, OR DIVORCED Widowed · NAME OF HUSBAND OR WIFE Phelinda Stephens · BIRTHPLACE OF DECEASED England · NAME OF "
                          "FATHER Thomas Stephens · BIRTHPLACE OF FATHER England · MAIDEN NAME OF MOTHER Elizabeth [illegible; terminal s] · BIRTHPLACE OF "
                          "MOTHER England · OCCUPATION OF DECEASED Iron [illegible] · (Informant) Grant Stephens (Address) New Albany · Geo. C. Sh[...] M.D., New "
                          "Albany Ind., Health Officer · MEDICAL CERTIFICATE OF DEATH · DATE OF DEATH Oct [?] 1910 · I HEREBY CERTIFY, That I attended deceased "
                          "from Sept 20 1910 to Oct 4 1910, that I last saw h[im] alive on Oct 2 1910 and that death occurred, on the date stated above, at [??] "
                          "[A]M · THE CAUSE OF DEATH was as follows: [C/K]atarrhal Pneumonia complicating Bronchial Asthma (Duration) 10 · Contributory Chronic "
                          "Cystitis · (Signed) Wm. [?]ilgore M.D. (Address) New Albany Ind. · SPECIAL INFORMATION [blank] · PLACE OF BURIAL OR REMOVAL Fairview · "
                          "DATE OF BURIAL Oct 7 [19]10 · UNDERTAKER [S]ellick Bros[?] · No. OF LICENSE 118[?] · ADDRESS New Albany · WAS THE BODY EMBALMED? Yes")
    s["transcription_note"] = ("Every field on the certificate is transcribed; the bracketed ellipsis in 'Geo. C. Sh[...]' marks the letters of the "
                               "Health Officer's surname after Sh that are not legible in this hand, not text passed over. Every other unread glyph is "
                               "marked in place ([?], [??], [illegible]).")
    assert "m338-dob" in s["verified_against_image"] and "m338-wife-name" in s["verified_against_image"], "338: the engine ledger summary is missing"
    s["verified_against_image"] += (" ENGINE DISSENTS, RESOLVED: the blind reader's 'January 11, 1819' is contradicted by the certificate's own AGE line (81 years), "
                                    "by the 1880 census (50 in 1880) and by the orchestrator's 5x re-read of the third digit (it carries the foot of this clerk's 2; the "
                                    "day's two 1s are plain strokes) - 1829 stands, the dissent stays on the record; its 'Melinda S[...]' for the wife agrees on "
                                    "'-elinda' and a capital-S surname and is otherwise unresolved - 'Phelinda Stephens' stands on the orchestrator and the verifier; "
                                    "its 'unresolvable' for the occupation is adopted for the second word. "
                                    "VERIFIER PASS (fresh opus subagent, blind to the drafting, 4x-14x with contrast passes): CONFIRMED Floyd / New Albany, "
                                    "William H. Stephens (initial consistent with H), Male, White, January 11 1829, 81 8 23, Widowed, Phelinda Stephens, England "
                                    "x3, THOMAS STEPHENS WITHOUT A MIDDLE INITIAL (the stroke is the clerk's disjoined capital S, compared with the FULL NAME "
                                    "line), Grant Stephens / New Albany, 'to Oct 4 1910', Bronchial Asthma / 10, Chronic Cystitis, Fairview, Oct 7 1910, "
                                    "Embalmed Yes. DIFFERENT, adopted: cause '[C/K]atarrhal Pneumonia' (9 letters, two tall loops, doubled r), not Lobar; "
                                    "'last saw alive Oct 2' (the clerk's 2), not 3; street number 17[2/4]2. UNRESOLVED, adopted as illegible: the day of death "
                                    "(a single faded stroke; the ink below it is the printed word Day), the registered number (only a final 7), the stamp's "
                                    "middle digit, the hour ('11:20' is not on the page: two marks then A M), the mother's surname (x-height word, terminal s, no "
                                    "J or A), the occupation's second word (buried in the printed rule), the physician's initial, the undertaker, the licence's "
                                    "last digit. The orchestrator's first readings of those fields are withdrawn.")
    s = S[IMG339]
    s["transcription"] = ("SCHEDULE I.-Free Inhabitants in [blank] in the County of Davie State of North Carolina enumerated by me, on the 5d [5th] "
                          "day of September 1850. Burgess Gaither Ass't Marshal · [82 / stamped 411] · [printed column headings:] 1 Dwelling-houses "
                          "numbered in the order of visitation · 2 Families numbered in the order of visitation · 3 The Name of every Person whose usual "
                          "place of abode on the first day of June, 1850, was in this family · DESCRIPTION 4 Age · 5 Sex · 6 Color, White, black, or "
                          "mulatto · 7 Profession, Occupation, or Trade of each Male Person over 15 years of age · 8 Value of Real Estate owned · 9 PLACE "
                          "OF BIRTH, Naming the State, Territory, or Country · 10 Married within the year · 11 Attended School within the year · 12 "
                          "Persons over 20 y'rs of age who cannot read & write · 13 Whether deaf and dumb, blind, insane, idiotic, pauper, or convict · "
                          "[left margin: the right edge of the preceding sheet - State / Ass't Marshal. / Whether deaf and dumb, blind, insane, idiotic, "
                          "pauper, or convict. / 13] · [line 16] 555 555 George W. Graves 50 M [blank] Farmer 250 Davie County · [17] Margaret 56 F "
                          "[ditto] [col. 12 marked /; col. 13 marked with a check, as on nine other lines of the page] · [18] Jacob 22 M [ditto = Farmer] "
                          "[ditto = Davie County] · [line 19] 556 556 John Turner 48 M Farmer 650 [ditto]")
    s["transcription_note"] = ("The printed headings are transcribed with the handwriting because the page carries both and because the machine "
                               "cross-check (ocrcheck.py) reads print: with the handwriting alone the sheet scored 13% agreement (job_061), with the "
                               "headings 27% (job_062). The day is written '5d'.")
    sub(s, "caption", "Note: the capture shows two blurred patches on line 18 (the image as Ancestry serves it).",
        "Note: the capture shows two blurred patches on line 18 as Ancestry serves the image - one across the dwelling/family cells and the name cell to the right of 'Jacob', one across the occupation cell (the ditto survives inside it); anything written after 'Jacob' is unrecoverable from this file.")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind): CONFIRMED the header (Davie, North Carolina, 5th September 1850 written '5d', "
                                    "Burgess Gaither, 82 / 411), 555 555, George W. Graves 50 M Farmer 250 Davie County, Margaret 56 F, Jacob 22 M with dittos, "
                                    "556 556 John Turner 48 Farmer 650; found Margaret's line marked in col. 13 as well as col. 12 (adopted) and confirmed the two "
                                    "blurred patches on line 18.")
    s = S[IMG340]
    sub(s, "caption", "(the county's typed Cott index, sheet 96 series, G surnames), the entry '9 7 1850 | Graves Jacob | Casey Patience' - JACOB GRAVES (ahn 94) MARRIED PATIENCE CASEY ON 7 SEP 1850 in Davie County.",
        "(the county's typed Cott index - 'No. 96' is the Cott Surname Key Table number, the sheet-number corner is blank - G surnames), the entry '9 7 1850 | Graves Jacob | Casey Patience': the date sits on the first line of the two-line entry, which the header designates '1. DATE ISSUED'; the '2. DATE MARRIED' line is blank. So: JACOB GRAVES (ahn 94) TOOK OUT THE BOND TO MARRY PATIENCE CASEY ON 7 SEP 1850 in Davie County; no date of marriage is recorded.")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind): every typed character of the 22 entries confirmed; the Graves/Casey entry has "
                                    "7 Sep 1850 on the DATE ISSUED line only, the DATE MARRIED line and every other column blank; 'No. 96' is the Cott key-table number.")
    s = S[IMG341]
    sub(s, "caption", "- the bride's-side entry for the same marriage:", "- the bride's-side entry for the same bond (7 Sep 1850 on the DATE ISSUED line; the DATE MARRIED line, the officiant and the place blank, where neighbouring entries carry both dates):")
    sub(s, "transcription", "3 31 1851 Cartner Margaret / Roberts Paschal · 4 16 1851 Call Minerva / Foster Colman · 8 5 1851 Call Elizabeth Ann / Chaplin Solomon ·",
        "3 31 1851 Cartner Margaret / 4 1 1851 Roberts Paschal, Joseph Shive J P, Timothy McGuire, A A Harbin · 4 16 1851 Call Minerva / 4 17 1851 Foster Colman, A U Hanes J P, William H Wiseman, C Harbin Clk. · 8 5 1851 Call Elizabeth Ann / 8 5 1851 Chaplin Solomon, Wm. Baity J P, Henry Carter, C Harbin Clk. ·")
    sub(s, "transcription", "11 7 1850 Cartner Susanah / Daywalt David, Joseph Shive J P, Samuel Walker, W. Turner ·", "11 7 1850 Cartner Susanah / 11 7 1850 Daywalt David, Joseph Shive J P, Samuel Walker, W. Turner ·")
    sub(s, "transcription", "8 21 1851 Casey Emeline / Jackson William F (X), Chas. Anderson J P, Phillip Jackson, C Harbin ·", "8 21 1851 Casey Emeline / 8 21 1851 Jackson William F (X), Chas. Anderson J P, Phillip Jackson, C Harbin ·")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind): the Casey/Graves entry confirmed verbatim, including the witnesses Nathan Graves (X) "
                                    "and C Harbin, with 7 Sep 1850 on the DATE ISSUED line and the DATE MARRIED, officiant and place blank; the neighbouring "
                                    "entries' second-line dates added.")
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: verifier findings folded into 338-341; 339 headings added")

    # ---- readings.json: corrected texts (same crops)
    d = death44["event_id"]; pr = par44["event_id"]; oc = occ44["event_id"]; hh = hh94["event_id"]; b = birth44["event_id"]
    crop.record(IMG338, fr338(1100, 180, 3800, 700), 1.2, "Floyd / New Albany / New Albany, No. 17[2/4]2 Shelby St. / Registered No. [illegible; final 7] / stamp 4[5/6]6", d + "-place", note="PLACE OF DEATH block and registration number; verifier: registered number illegible, street number 17[2/4]2.")
    crop.record(IMG338, fr338(2450, 850, 3900, 1450), 1.5, "Oct [?] 1910 / Sept 20 1910 to Oct 4 1910 / Oct 2 1910 / at [??] [A]M / [C/K]atarrhal Pneumonia complicating Bronchial Asthma / 10 / Chronic Cystitis", d + "-deathdate", note="DATE OF DEATH, attendance and cause; the day digit will not resolve (C056); verifier: Katarrhal, Oct 2, hour illegible.")
    crop.record(IMG338, fr338(2100, 1030, 2480, 1160), 5, "11 1829", b + "-year5x", note="The year of birth at 5x: the third digit carries the foot of the clerk's 2 (the day's two 1s are plain strokes). Re-read after the blind engine reader's 1819; the AGE line (81) and the 1880 census (50) agree with 1829.")
    crop.record(IMG338, fr338(1350, 1600, 2500, 2210), 1.6, "England / Thomas Stephens / England / Elizabeth [illegible; terminal s] / England", pr + "-parents", note="BIRTHPLACE OF DECEASED, FATHER, MOTHER fields; engine targets m338-father-name, m338-mother-name; verifier: no middle initial, mother's surname illegible.")
    crop.record(IMG338, fr338(1350, 2200, 2500, 2330), 2, "Iron [illegible]", oc + "-occupation", note="OCCUPATION OF DECEASED; the second word sits on the printed rule; engine target m338-occupation returned unresolvable.")
    crop.record(IMG339, fr339(300, 1850, 3618, 2110), 0.9, "555 555 George W. Graves 50 M Farmer 250 Davie County / Margaret 56 F [ditto] [cols. 12 and 13 marked] / Jacob 22 M [ditto] [ditto]", hh + "-lines16-18", note="Lines 16-18 of the 1850 Davie County sheet; verifier confirmed every value and the col. 13 mark on Margaret's line.")
    crop.record(IMG339, fr339(300, 60, 3618, 300), 0.6, "Davie / North Carolina / 5d [5th] September 1850 / Burgess Gaither / 82 / 411", hh + "-header", note="Sheet header; the day written '5d'.")
    print("readings: 7 recorded (6 corrected, 1 new: the year at 5x)")

    # ---- conflicts.json: C056 - the certificate does not decide
    p = os.path.join(REC, "conflicts.json"); cf = json.load(open(p, encoding="utf-8"))
    c56 = next(c for c in cf if c.get("subject_ahn") == 44 and "4 or 5 October 1910" in c.get("question", ""))
    c56["positions"][0]["support"] = ("His death certificate (image 338): DATE OF DEATH 'Oct [?] 1910' - the day digit is a single faded stroke that neither "
                                      "the orchestrator nor the blind verifier could resolve (it matches neither the clerk's 4 nor his 2 cleanly; the certificate "
                                      "holds no 5 to compare); Ancestry's indexer read 5; the physician attended 'to Oct 4 1910' and last saw him alive Oct 2.")
    c56["positions"][0]["type"] = "record (the certificate; the digit unreadable) and its index"
    c56["note"] = ("The certificate's age at death (81 y 8 m 23 d from 11 Jan 1829) is exact for 4 Oct and one day short for 5 Oct, which favours the 4th, "
                   "as does the city register's card. The certificate itself does not decide. Carried to the MONTH (" + d + ").")
    json.dump(cf, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("conflicts: C056 updated")

if __name__ == "__main__":
    main()
