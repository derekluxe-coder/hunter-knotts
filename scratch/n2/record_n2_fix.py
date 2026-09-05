# -*- coding: utf-8 -*-
"""5 Sep 2026, afternoon session: VERIFIER PASS folded in + gate fixes, after scratch/n2/record_n2.py.
A fresh opus subagent (blind to the drafting) re-read all eight new images at 4x-24x. Its findings that change the
record: Emma Miller's birth day is APRIL 27 (not 21 - the age 55 y 2 m 12 d is then exact); the embalmer's licence on
image 328 reads 2885; 'Lafayett' on the 1860 sheet; the 1910 ownership columns; '510' is a margin note on the 1920
sheet; the husband's given name on images 328/333 is hedged ([S]uman / [S/L]uman); the undertaker is [C/G]ipe; the
1870 personal estate resolves to 300 and the mother's given name there has no 'm'. Gate fixes: ahn 47 keeps the
married surname in her name (E0081 lists 'Margaret Birkenbine' as a parent); readings for E0277/E0278/E0280; the
printed column headings of the 1860 sheets added to their transcriptions. Record edits ONLY in record/."""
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
DIMS = {IMG332: (3950.0, 2648.0), IMG335: (4811.0, 6310.0)}
def fr(img, x0, y0, x1, y1):
    W, H = DIMS[img]
    return [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)]

VER = ("Independent verifier pass (fresh opus subagent, 5 Sep 2026, blind to the drafting): re-read every field at 4x-24x "
       "against same-page exemplars; its findings are folded into the source's verified_against_image and into this event; "
       "re-verified.")
HEAD1860 = ("[printed column headings:] Dwelling-houses numbered in the order of visitation · Families numbered in the order of "
            "visitation · The name of every person whose usual place of abode on the first day of June, 1860, was in this family · "
            "DESCRIPTION: Age · Sex · Color, White, black, or mulatto · Profession, Occupation, or Trade of each person, male and "
            "female, over 15 years of age · VALUE OF ESTATE OWNED: Value of Real Estate · Value of Personal Estate · Place of Birth, "
            "Naming the State, Territory, or Country · Married within the year · Attended School within the year · Persons over 20 "
            "y'rs of age who cannot read & write · Whether deaf and dumb, blind, insane, idiotic, pauper, or convict · [footer:] No. "
            "white males · No. white females · No. colored males · No. colored females · No. foreign born · No. deaf and dumb · No. "
            "blind · No. insane · No. idiotic · No. paupers · No. convicts")

def sub(obj, key, old, new, must=True):
    v = obj.get(key) or ""
    if old not in v:
        if must: raise SystemExit(f"fix: {obj.get('id') or obj.get('event_id')} {key}: {old[:50]!r} not found")
        return
    obj[key] = v.replace(old, new)

def main():
    # ---- persons.json: ahn 47 keeps the married surname (E0081 and the parent-name gate look for 'Margaret Birkenbine')
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    p47 = next(x for x in ps if x.get("ahn") == [47])
    assert p47["name"] == "Margaret E. Graves", p47["name"]
    p47["name"] = "Margaret E. (Graves) Birkinbine"
    p47["notes"] = [n.replace("The chart name changes from Margaret Birkenbine to Margaret E. Graves (maiden name, the record's convention);",
                              "The chart name becomes Margaret E. (Graves) Birkinbine (maiden name in parentheses, as Felinda (Johnson) Stephens is carried);")
                    for n in p47["notes"]]
    p47["notes"].append("5 SEP 2026, VERIFIER PASS: a fresh reader blind to the drafting confirmed on her 1935 certificate the father 'Jacob "
                        "Graves' and the mother's field as a ditto under 'Unknown'; the husband's given name has its first letter struck over "
                        "the printed word WIFE and is carried as '[S]uman'; the embalmer's licence reads 2885.")
    p95 = next(x for x in ps if x.get("ahn") == [95])
    p95["notes"] = [n.replace("'Graves [P/E/C]..lina', 37, keeping house, born North Carolina, head of the 1870",
                              "'Graves [P/E/C]..lina' (the capital and the second letter will not resolve; no m in the word, so the blind reader's 'Emeline' is not supported by the strokes), 37, keeping house, born North Carolina, head of the 1870")
                    for n in p95["notes"]]
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 47 renamed; 47/95 notes")

    # ---- sources.json
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    S = {s["id"]: s for s in src}
    s = S[IMG328]
    sub(s, "caption", "husband Suman Williams;", "husband [S]uman Williams (the given name's first letter is struck over the printed word WIFE and does not resolve; the rest reads -uman);")
    sub(s, "caption", "undertaker R[o/y]ger C. Cipe, Alex.; \"\n\"embalmed Yes, license 2883;", "X", must=False)
    sub(s, "caption", "undertaker R[o/y]ger C. Cipe, Alex.; embalmed Yes, license 2883;", "undertaker R[o/y]ger C. [C/G]ipe, Alex.; embalmed Yes, license 2885 (last digit a flat-topped typed 5, like the 5s of 1855 and 1935 on the same sheet);")
    sub(s, "caption", "cause Chr[onic] Endocarditis, contributory Apoplexy;", "cause Chr[onic] Endocarditis with a handwritten duration mark '[9?] y' on the line below, contributory Apoplexy; Local No. blank; a marginal '1' beside the date of birth (a coder's tick);")
    sub(s, "caption", "death at 3[:?]15 P.M.;", "death at 3[:??] P.M. (the hour reads 3, an 8 not excluded; the minutes do not resolve);")
    sub(s, "transcription", "NAME OF HUSBAND OR WIFE Suman Williams", "NAME OF HUSBAND OR WIFE [S]uman Williams")
    sub(s, "transcription", "UNDERTAKER R[o/y]ger C. Cipe ADDRESS Alex. · WAS THE BODY EMBALMED? Yes · EMBALMER'S LICENSE No. 2883", "UNDERTAKER R[o/y]ger C. [C/G]ipe ADDRESS Alex. · WAS THE BODY EMBALMED? Yes · EMBALMER'S LICENSE No. 2885")
    sub(s, "transcription", "at 3[:?]15 P.M.", "at 3[:??] P.M.")
    sub(s, "transcription", "The principal cause of death: Chr Endocarditis ·", "The principal cause of death: Chr Endocarditis · [second line, handwritten] [9?] y ·")
    sub(s, "transcription", "Registered No. 21926 ·", "Local No. [blank] · Registered No. 21926 ·")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting, 4x-24x): CONFIRMED Registered No. 21926, the name, "
                                    "Feb. 26--1855, 80/4/22, N.C., FATHER 'Jacob Graves', the mother's two ditto marks under 'Unknown', informant, Park View "
                                    "July 19 1935, July 17th 1935, the causes. DIFFERENT: licence 2885 (typed 5), adopted. UNRESOLVED: the husband's "
                                    "first letter (struck over WIFE), the undertaker's C/G, the minutes of the hour of death; the hedges above follow it.")
    s = S[IMG329]
    sub(s, "caption", "DATE OF BIRTH APRIL 21 1874; AGE 55 years 2 months 12 days (the arithmetic from 21 Apr 1874 to 9 Jul 1929 gives 55 y 2 m 18 d; recorded as written);",
        "DATE OF BIRTH APRIL 27 1874 (the day's second digit a typed 7 - flat top bar, descending diagonal - not the 1 of this machine; first read 21, corrected by the verifier); AGE 55 years 2 months 12 days, which is exactly 27 Apr 1874 to 9 Jul 1929;")
    sub(s, "caption", "HOUSEWIFE; BIRTHPLACE INDIANA;", "HOUSEWIFE (the F strikes weakly, 'HOUSEWIrE' on the paper); BIRTHPLACE INDIANA;")
    sub(s, "caption", "death at 1[?] P.M.; cause Hemiplegia [L?H?], duration 5 ds;", "death at 1[2] P.M.; cause Hemiplegia [L?H?], duration 5 ds, with a large handwritten '66' (a statistician's cause code, another ink) across the duration line;")
    sub(s, "transcription", "DATE OF BIRTH APRIL 21 [1]874", "DATE OF BIRTH APRIL 27 [1]874")
    sub(s, "transcription", "FULL NAME EMMA MILLER ·", "FULL NAME EMMA [pen caret] MILLER ·")
    sub(s, "transcription", "at 1[?] P.M.", "at 1[2] P.M.")
    sub(s, "transcription", "Hemiplegia ([L?H?]) (Duration) 5 ds", "Hemiplegia ([L?H?]) [66 written across the line] (Duration) 5 ds")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting): DIFFERENT - DATE OF BIRTH is APRIL 27 1874, not 21 (the "
                                    "orchestrator misread a typed 7 as 1; the certificate's age 55 y 2 m 12 d is exact from 27 Apr 1874 to 9 Jul 1929); adopted. "
                                    "CONFIRMED: 23616, EMMA MILLER, WILLIAM MILLER, NATHINAL BERKINBINE / INDIANA / MARGARET GRAVES / N.CAROLINA, 7-9-1929, "
                                    "PARK VIEW, HERITAGE & SON, 1309. Noted: the '66' cause code, the caret, the broken F.")
    s = S[IMG330]
    sub(s, "transcription", "Post Office Clarksville. Page No. 52 ·", "Post Office Clarksville. Page No. 52 · " + HEAD1860 + " ·")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting, 4x-24x): CONFIRMED family 391 (the column runs 390/391/392 "
                                    "on lines 21/23/30), 'Perlina P' 26 (the r a small angular stroke as in Margaret/Martha), George W 9 (closed loop over a "
                                    "descender, like the 9 of 391), Sarah M 7, 'Margaret E' 5, Martha J. S. 2, Baby 2/12, every ditto to N.C.; household 391 is "
                                    "exactly lines 23-29.")
    s = S[IMG331]
    sub(s, "caption", "personal estate [2/3]00, North Carolina", "personal estate 300 (a two-bowl 3; the 2s of 299/294 on the same line have a flat base), North Carolina")
    sub(s, "caption", "The mother's given name is read three ways here - P[u]lina by the orchestrator, Emeline by the blind reader who passed controls, Culina by Ancestry's indexer - and is left open;",
        "The mother's given name is read three ways here - P[u]lina by the orchestrator, Emeline by the blind reader who passed controls, Culina by Ancestry's indexer - and is left open; the verifier's letter-by-letter read is a capital of one large loop (P, E or C, not separable), one short letter, then l-i-n-a, with no m anywhere in the word, so 'Emeline' is not supported by the strokes;")
    sub(s, "transcription", "Keeping house [blank] [2/3]00 North Carolina", "Keeping house [blank] 300 North Carolina")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting): personal estate resolves to 300; the mother's given name "
                                    "is '[P/E/C]?lina' with no m (the sonnet 'Emeline' unsupported); Margaret 14, Martha 13, Emma 10 (a closed 0) and all "
                                    "North Carolina entries CONFIRMED; household 299/294 is exactly lines 22-25.")
    s = S[IMG332]
    sub(s, "caption", "Oa [own account], yes yes, [owned] [free] F[arm] 97;", "Oa [own account], no, 0, yes yes, then the ownership columns: col. 26 one letter that does not resolve, col. 27 (free or mortgaged) blank, col. 28 F, col. 29 97; a stamped '602' at the top right of the sheet;")
    sub(s, "transcription", "yes yes [blank] [blank] [blank] R[?] F 97 ·", "yes yes [blank] [blank] [blank] [col. 26: one letter, not resolved] [col. 27 blank] F 97 ·")
    sub(s, "transcription", "Enumerated by me on \"\n\"the 28th", "X", must=False)
    sub(s, "transcription", "Ben H. Roby, Enumerator ·", "Ben H. Roby, Enumerator · [stamped top right] 602 ·")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting): CONFIRMED 238 241, Nathaniel head 62 M1 35, Margaret wife 55 "
                                    "M1 35 3 2, the birthplaces, Oa/no/0; DIFFERENT: the ownership tail - col. 27 is blank and col. 26 does not resolve; adopted.")
    s = S[IMG333]
    sub(s, "caption", "Williams Suman, head, O F [owned, free], M W 52, M, yes \"\n\"yes,", "X", must=False)
    sub(s, "caption", "Williams Suman, head,", "Williams [S/L]uman (a script capital S or L, then a run of minims; 'Suman' is the rendering that matches the typed '-uman' of image 328), head,")
    sub(s, "caption", "Beaterman, Paper Mill, W[age worker], 510;", "Beaterman, Paper Mill, W[age worker]; '510' written in the right margin outside the ruled columns beside line 71; Supervisor's District 878;")
    sub(s, "transcription", "Township · Enumeration District No. 122 ·", "Township · Supervisor's District No. 878 · Enumeration District No. 122 ·")
    sub(s, "transcription", "[line 71] X 95 95 Williams Suman head", "[line 71] X 95 95 Williams [S/L]uman head")
    sub(s, "transcription", "Beaterman Paper Mill W 510 ·", "Beaterman Paper Mill W [right margin: 510] ·")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting): CONFIRMED 95 95, Williams, head O F M W 52 M, Indiana / N. "
                                    "Carolina / Indiana, Beaterman Paper Mill W; Margaret E. wife F W 65 M, N. Carolina x3; DIFFERENT: '510' is a margin "
                                    "note, not a column value, and the Supervisor's District (878) was omitted; adopted. UNRESOLVED: the head's given name letters.")
    s = S[IMG334]
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting, 4x-24x): CONFIRMED 17918, Rebecca Ann Stephens, F W, "
                                    "'widow' (the word as written), Harry Stephens, 1876 (last digit an open-loop 6; month and day blank), 51, 'Patient in "
                                    "State Hosp for past 10 yrs.', five 'Unk' fields, R. McAdams, June 16 1927, Pulmonary Tuberculosis, Chronic Insanity, 10 "
                                    "yrs, Madison Co., I.O.O.F. Alexandria, June 18 1927, Heritage & Son, 2072. UNRESOLVED: the minutes and A/P of the hour.")
    s = S[IMG335]
    sub(s, "caption", "1860 U.S. CENSUS, \"\n\"Lafayette Township,", "X", must=False)
    sub(s, "caption", "Lafayette Township, Madison County, Indiana, page 84 (stamped 311),", "Lafayette Township (written 'Lafayett Township'), Madison County, Indiana, page 84 (stamped 311),")
    sub(s, "caption", "John Do 4 M [ditto] [school]; Francis Do 11/12 M Ia.", "John[y?] Do 4 M [ditto] [school]; Franc[i/e]s Do 11/12 M Ia ('Ia' as written; Indiana is the expansion).")
    sub(s, "transcription", "SCHEDULE 1.-Free Inhabitants in Lafayette Township in the County of Madison", "SCHEDULE 1.-Free Inhabitants in Lafayett Township in the County of Madison")
    sub(s, "transcription", "Post Office Anderson Ind. ·", "Post Office Anderson Ind. · " + HEAD1860 + " ·")
    sub(s, "transcription", "[12] John Do 4 M [ditto] [1] \"\n\"· [13] Francis", "X", must=False)
    sub(s, "transcription", "[12] John Do 4 M [ditto] [1] · [13] Francis Do 11/12 M Ia", "[12] John[y?] Do 4 M [ditto] [1] · [13] Franc[i/e]s Do 11/12 M Ia")
    s["verified_against_image"] += (" VERIFIER PASS (fresh opus subagent, blind to the drafting): CONFIRMED 603 603, David 35 (a flat-topped 5) Farmer 150 "
                                    "Ohio (written out, with a check), Sarah 32 F 'Ia' as written, Nath'n 12, Delila 8, John 4, the 11/12; the surname letter by "
                                    "letter 'B?rkenb?n[e]' with the minims unresolved; DIFFERENT: 'Lafayett' (no final e), 'Franc[i/e]s', John's terminal "
                                    "flourish (a y?); adopted.")
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: verifier findings folded into 328-335")

    # ---- events.json
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    E = {e["event_id"]: e for e in ev}
    for eid in ("E0267", "E0268", "E0269", "E0270", "E0271", "E0272", "E0273", "E0274", "E0275", "E0276", "E0277", "E0278",
                "E0279", "E0280", "E0281", "E0282", "E0283", "E0284", "E0285", "E0286", "E0287"):
        E[eid]["read_by"] = (E[eid].get("read_by") or "") + " " + VER
    sub(E["E0267"], "quote", "at 3[:?]15 P.M.", "at 3[:??] P.M.")
    E["E0267"]["note"] += " Quote corrected after the verifier pass (the minutes of the hour do not resolve); re-verified on the image."
    sub(E["E0270"], "quote", "NAME OF HUSBAND OR WIFE Suman Williams", "NAME OF HUSBAND OR WIFE [S]uman Williams")
    sub(E["E0270"], "quote", "1920 census: Williams Suman head", "1920 census: Williams [S/L]uman head")
    sub(E["E0270"], "basis", "her 1935 certificate (image 328) has husband 'Suman Williams' and", "her 1935 certificate (image 328) has husband '[S]uman Williams' (first letter struck over the printed WIFE) and")
    E["E0270"]["note"] += " Quote corrected after the verifier pass (the husband's given name hedged: [S]uman on the certificate, [S/L]uman on the 1920 sheet); re-verified on both images."
    sub(E["E0271"], "basis", "Emma Miller's certificate gives father 'NATHINAL BERKINBINE' and birth 21 Apr 1874", "Emma Miller's certificate gives father 'NATHINAL BERKINBINE' and birth 27 Apr 1874")
    sub(E["E0273"], "quote", "Keeping house [2/3]00 North Carolina", "Keeping house 300 North Carolina")
    E["E0273"]["note"] = (E["E0273"].get("note") or "") + " Quote corrected after the verifier pass (the personal-estate figure resolves to 300); re-verified on the image."
    sub(E["E0275"], "quote", "X 95 95 Williams Suman head", "X 95 95 Williams [S/L]uman head")
    sub(E["E0275"], "quote", "Beaterman Paper Mill W 510 /", "Beaterman Paper Mill W [right margin: 510] /")
    sub(E["E0275"], "basis", "the husband's given name is written Suman here and on her \"\n\"1935 certificate.", "X", must=False)
    sub(E["E0275"], "basis", "the husband's given name is written Suman here and on her 1935 certificate.", "the husband's given name is read [S/L]uman here (a script capital and a run of minims) and [S]uman on her 1935 certificate; 'Suman' is the consistent rendering.")
    E["E0275"]["note"] = (E["E0275"].get("note") or "") + " Quote corrected after the verifier pass ('510' is a margin note; the given name hedged); re-verified on the image."
    sub(E["E0276"], "quote", "UNDERTAKER R[o/y]ger C. Cipe ADDRESS Alex. · WAS THE BODY EMBALMED? Yes · EMBALMER'S LICENSE No. 2883", "UNDERTAKER R[o/y]ger C. [C/G]ipe ADDRESS Alex. · WAS THE BODY EMBALMED? Yes · EMBALMER'S LICENSE No. 2885")
    sub(E["E0276"], "basis", "undertaker R[o/y]ger C. Cipe, \"\n\"Alex.; embalmed Yes, license 2883.", "X", must=False)
    sub(E["E0276"], "basis", "undertaker R[o/y]ger C. Cipe, Alex.; embalmed Yes, license 2883.", "undertaker R[o/y]ger C. [C/G]ipe, Alex.; embalmed Yes, license 2885.")
    E["E0276"]["note"] = (E["E0276"].get("note") or "") + " Quote corrected after the verifier pass (licence 2885, the undertaker's initial C/G); re-verified on the image."
    sub(E["E0277"], "basis", "reads and writes, owns his farm free of mortgage, farm schedule 97;", "reads and writes; the ownership columns carry one letter that does not resolve, a blank free-or-mortgaged column, F[arm] and the farm-schedule number 97;")
    sub(E["E0285"], "quote", "Keeping house [2/3]00 North Carolina", "Keeping house 300 North Carolina")
    E["E0285"]["note"] = (E["E0285"].get("note") or "") + " Quote corrected after the verifier pass (300); re-verified on the image."
    sub(E["E0285"], "basis", "keeping house, personal estate [2/3]00, born North Carolina", "keeping house, personal estate 300, born North Carolina", must=False)
    sub(E["E0278"], "quote", "603 603 David B[u]rkenb[u]n[e] 35 M Farmer 150 Ohio / Sarah Do 32 F Ia / Nath'n Do 12 M [ditto] / Delila Do 8 F / John Do 4 M / Francis Do 11/12 M Ia",
        "603 603 David B[u]rkenb[u]n[e] 35 M Farmer 150 Ohio / Sarah Do 32 F Ia / Nath'n Do 12 M [ditto] / Delila Do 8 F / John[y?] Do 4 M / Franc[i/e]s Do 11/12 M Ia")
    E["E0278"]["note"] = (E["E0278"].get("note") or "") + " Quote corrected after the verifier pass (John[y?], Franc[i/e]s); re-verified on the image."
    for eid in ("E0278", "E0279", "E0280"):
        sub(E[eid], "place", "Lafayette Township, Madison County, Indiana (page 84,", "Lafayette Township (written 'Lafayett'), Madison County, Indiana (page 84,")
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events: verifier corrections applied")

    # ---- readings.json: the three CONFIRMED single-source events the gate flagged, plus corrected reading texts
    crop.record(IMG332, fr(IMG332, 150, 2130, 3950, 2220), 1, "238 241 Birkinbine Nathaniel head M W 62 M1 35 Indiana United States United States English farmer home farm Oa no 0 yes yes [col. 26 unresolved] [col. 27 blank] F 97", "E0277-line92", note="Line 92; engine target m332-birkinbine-lines92-93 (opus + sonnet passed, tier B); verifier confirmed 62 / M1 35.")
    crop.record(IMG335, fr(IMG335, 250, 2240, 4811, 2380), 0.6, "Nath'n Do 12 M [ditto = Ind.] [attended school 1]", "E0278-line10", note="Line 10 of the 1860 sheet; verifier confirmed.")
    crop.record(IMG335, fr(IMG335, 250, 2115, 4811, 2260), 0.6, "Sarah Do 32 F Ia [cannot read & write 1]", "E0280-line9", note="Line 9 of the 1860 sheet; 'Ia' as written; verifier confirmed.")
    crop.record(IMG329, fr_329(270, 890, 1320, 1160), 1.5, "APRIL 27 [1]874 / 55 2 12", "E0271-dob-age", note="Emma's DATE OF BIRTH and AGE, typed; the day is 27 (typed 7; first read 21, corrected by the verifier); 27 Apr 1874 to 9 Jul 1929 is exactly 55 y 2 m 12 d.")
    crop.record(IMG328, fr_328(380, 915, 1450, 1000), 1.5, "[S]uman Williams", "E0270-husband", note="NAME OF HUSBAND OR WIFE, typed; the first letter struck over the printed word WIFE, not resolved.")
    crop.record(IMG328, fr_328(380, 1800, 1450, 2250), 1.4, "Henry S. Williams / Alexandria / Park View, Alex. / July 19 1935 / R[o/y]ger C. [C/G]ipe / Alex. / Yes / 2885", "E0276-burial", note="Informant and burial block, typed; licence 2885 per the verifier and the orchestrator's re-read.")
    crop.record(IMG331, fr_331(250, 2610, 3100, 3000), 0.85, "299 294 Graves [P/E/C]..lina 37 F W Keeping house 300 North Carolina / Margaret 14 F W At home North Carolina / Martha 13 / Emma 10", "E0273-lines22-25", note="Lines 22-25; engine target m331-graves-hh299-lines22-25 (sonnet passed, opus VOID); verifier: 300, no m in the given name.")
    crop.record(IMG333, fr_333(200, 1440, 4060, 1590), 1, "X 95 95 Williams [S/L]uman head O F M W 52 M yes yes Indiana N. Carolina Indiana yes Beaterman Paper Mill W [right margin: 510] / Margaret E. wife F W 65 M yes yes N. Carolina x3 yes none", "E0275-lines71-72", note="Lines 71-72, full width; engine target m333-williams-lines71-72 (opus + sonnet passed, tier B); verifier: 510 is a margin note.")
    crop.record(IMG335, fr(IMG335, 250, 2000, 4811, 2750), 0.6, "603 603 David B[u]rkenb[u]n[e] 35 M Farmer 150 Ohio / Sarah Do 32 F Ia / Nath'n Do 12 M / Delila Do 8 F / John[y?] Do 4 M / Franc[i/e]s Do 11/12 M Ia", "E0279-lines8-13", note="Lines 8-13, full width; engine target m335-birkinbine-hh603-lines8-13 (opus VOID on both controls; unvoted reading agreed); verifier confirmed 35, Ohio, Ia.")
    print("readings: 3 added, 6 corrected")

W328, H328 = 2732.0, 2464.0
W329, H329 = 2551.0, 2319.0
W331, H331 = 3616.0, 4528.0
W333, H333 = 4060.0, 2908.0
def fr_328(x0, y0, x1, y1): return [round(x0/W328, 4), round(y0/H328, 4), round(x1/W328, 4), round(y1/H328, 4)]
def fr_329(x0, y0, x1, y1): return [round(x0/W329, 4), round(y0/H329, 4), round(x1/W329, 4), round(y1/H329, 4)]
def fr_331(x0, y0, x1, y1): return [round(x0/W331, 4), round(y0/H331, 4), round(x1/W331, 4), round(y1/H331, 4)]
def fr_333(x0, y0, x1, y1): return [round(x0/W333, 4), round(y0/H333, 4), round(x1/W333, 4), round(y1/H333, 4)]

if __name__ == "__main__":
    main()
