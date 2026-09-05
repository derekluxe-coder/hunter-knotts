# -*- coding: utf-8 -*-
"""5 Sep 2026, night shift: corrections after the independent VERIFIER pass (a fresh opus subagent that
re-read media/322, 323, 324, 325, 326 against every new entry). Each edit below names the finding it answers.
The images were re-opened for every changed reading (read_by records it). Record edits ONLY in record/."""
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
IMG327 = "media/327_1850_census_Jefferson_Twp_Henry_IN_p386_header_zoom.jpg"
W322, H322 = 3959.0, 2919.0
W327, H327 = 984.0, 122.0
def fr322(x0, y0, x1, y1): return [round(x0/W322, 4), round(y0/H322, 4), round(x1/W322, 4), round(y1/H322, 4)]
def fr327(x0, y0, x1, y1): return [round(x0/W327, 4), round(y0/H327, 4), round(x1/W327, 4), round(y1/H327, 4)]
VER = ("Independent verifier pass, 5 Sep 2026 (fresh opus subagent, blind to the drafting): re-read every crop at "
       "2x-26x; its findings are recorded field by field below.")

def rep(text, old, new):
    assert old in text, "replace target missing: " + old[:70]
    return text.replace(old, new)

def load(n): return json.load(open(os.path.join(REC, n), encoding="utf-8"))
def save(n, o): json.dump(o, open(os.path.join(REC, n), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

def main():
    # ------------------------------------------------------------------ sources
    src = load("sources.json")
    S = {s["id"]: s for s in src}
    s = S[IMG322]
    s["caption"] = s["caption"].replace("married; DATE OF BIRTH 1848 June 22;",
        "'maried'; DATE OF BIRTH 1848 June 22 (a separate heavier '1'-shaped stroke sits above the second 2 of the day; "
        "the age arithmetic, 64 y 6 m 9 d, fits 22 exactly);")
    s["caption"] = rep(s["caption"], "by F. G. He[?]t M.D., Alexandria;", "by F. [G?]. He[??]t M.D., Alexandria;")
    s["caption"] = rep(s["caption"], "undertaker W. A. Heritage, Alexandria,", "undertaker W. [A/S]. Heritage, Alexandria,")
    s["caption"] = s["caption"].replace("Madison County, Boone Township, book mark 50:",
        "Madison County, Township '[scrawled word beginning B, overwritten] Boone', book mark 50:")
    s["caption"] = s["caption"].replace("BIRTHPLACE OF DECEASED 'Ha[n?]ry Co Ind' (the county word is not resolved; "
        "Ancestry's indexer read it 'Hungary Co');",
        "BIRTHPLACE OF DECEASED 'Ha[??]ry Co Ind' (H, a, two or three letters lost in an ink blot, then minims and r/y: "
        "the county word is not resolved by the orchestrator or the verifier; Ancestry's indexer read it 'Hungary Co'; "
        "'Co Ind' is faint);")
    s["transcription"] = (
        "[left third of the image: the certificate's printed instruction column for physicians (STRANGULATION, "
        "SUFFOCATION, SYNCOPE ... DEMENTIA, DROPSY, GANGRENE, HEART FAILURE, HEMORRHAGE), not transcribed] · PLACE OF "
        "DEATH County of Madison · Township of [scrawled word beginning B, overwritten] Boone · Town of [blank] · City of "
        "[blank] (No. [blank] St.; Ward [blank]) · Registered No. [blank] · [50 written at top right] · FULL NAME "
        "Nathaniel Birkinbine · SEX Male · COLOR White · DATE OF BIRTH 1848 (Month) June (Day) 22 [a separate heavier "
        "'1'-shaped stroke sits above the second 2] · AGE 64 years 6 months 9 days · If LESS than 1 day [blank] · SINGLE, "
        "MARRIED, WIDOWED, OR DIVORCED maried · NAME OF HUSBAND OR WIFE Nathaniel Birkinbine · BIRTHPLACE OF DECEASED "
        "Ha[??]ry Co Ind [county word not resolved; 'Co Ind' faint] · NAME OF FATHER David B[irkinbine] [pencil; the "
        "surname after B is a continuous scrawl: read 'Birkinbine' by the orchestrator, unresolved by two blind readers "
        "and the verifier] · BIRTHPLACE OF FATHER Heny Co Ind · MAIDEN NAME OF MOTHER [S/L]ara[h] [C/L/G]a[??] [pencil; "
        "read 'Sarah Carr' by the orchestrator; blind reader '[S/L]ara[h] Le[g?]i[s?]'; verifier '[S/L]ara[h]' + a "
        "surname beginning C, L or G; Ancestry index 'Larah Carr'] · BIRTHPLACE OF MOTHER Henry Co · OCCUPATION OF "
        "DECEASED [F/L]armer [read Farmer by the orchestrator; the verifier could not settle the capital] · THE ABOVE IS "
        "TRUE TO THE BEST OF MY KNOWLEDGE (Informant) Margret Birkinbine · (Address) [pencil, faint: an A and an l "
        "resolve, the rest does not] · BURIAL PERMIT ISSUED BY E. J. Beardsley · Filed Jan 3 1913 · DATE OF DEATH Dec. 31 "
        "1912 · I HEREBY CERTIFY, That I attended deceased from Aug. 28 1912 to Dec. 23 1912, that I last saw him alive on "
        "Dec. 23 1912, and that death occurred, on the date stated above, at 2 P. M. · The CAUSE OF DEATH was as follows: "
        "Neuritis · (Duration) [two figures, 1 and 9, sit over the yrs. and mos. blanks: '19', or 1 yr 9 mos] · "
        "Contributory (SECONDARY) Myocarditis · (Duration) [blank] · (Signed) F. [G?]. He[??]t M.D., 1/1 1913, (Address) "
        "Alexandria · SPECIAL INFORMATION only for Hospitals, Institutions and Transients: Former or Usual Residence "
        "[blank] · How long at Place of Death? [blank] · Where was disease contracted, if not at place of death? [blank] · "
        "PLACE OF BURIAL OR REMOVAL Parkview · DATE OF BURIAL Jan 3 191[2] · UNDERTAKER W. [A/S]. Heritage · No. OF "
        "LICENSE 1309 · ADDRESS Alexandria · WAS THE BODY EMBALMED? Yes")
    s["verified_against_image"] += (" " + VER + " The verifier confirmed: the death date and attendance dates; the age "
        "arithmetic; 'maried'; the spouse field carrying the deceased's own name; Margret Birkinbine; Parkview; the "
        "burial year's last digit really is a 2; 'Heny Co Ind' (no formed r) against 'Henry Co' (formed r); 1309; "
        "E. J. Beardsley; Filed Jan 3 1913. It could NOT resolve: the county word of the deceased's birthplace; the "
        "father's surname beyond 'B'; the mother's name beyond '[S/L]ara[h]' and a surname initial C/L/G; the F of "
        "Farmer; the informant's address; the physician's surname; the undertaker's second initial; the first "
        "(overwritten) word of the township field.")

    for sid in (IMG323, IMG324):
        s = S[sid]
        s["caption"] = s["caption"].replace(
            "Lines 1-4 are the tail of the Swope household above (Jane 8, Emely 6, Benjamin 4, Elizabeth 2; surname from the index).",
            "Lines 1-4 are the tail of the Swope household above (Jane Swope 8, Emely 6, Benjamin 4, Elizabeth 3; the "
            "surname is written on line 1).")
        s["caption"] = rep(s["caption"], "John W. G[?]ubbs Ass't Marshal'", "John W. Grubbs Ass't Marshal' (header read on media/327)")
        s["citation"] = s["citation"].replace("sheet stamped 386 (handwritten 771)",
                                              "sheet stamped 386 (handwritten 771; both read on the header zoom media/327)")
    S[IMG323]["caption"] += (" The sheet carries 42 enumerated lines (households 42 Birkinbine, 43 Hoover, 44 Sheets, 45 "
                             "Thompson, 46 a German-born household, 47 Metz); only the header and lines 5-8 are transcribed.")
    S[IMG323]["transcription"] = S[IMG323]["transcription"].replace("2[nd] day of October 1850. John W. G[?]ubbs Ass't Marshal · 386",
        "2nd day of October 1850. John W. Grubbs Ass't Marshal · 386 [stamped] · 771 [handwritten] [header read on media/327; "
        "at this file's 434-px width the handwritten fills and the stamp do not resolve on their own]")
    S[IMG323]["verified_against_image"] = ("Header read by the orchestrator at 3x on this file and settled on the zoomed capture "
        "media/327; the household lines are verified on media/324. " + VER + " On this file alone the verifier could not "
        "resolve the day, the enumerator's surname or the stamped number - hence media/327.")
    S[IMG324]["verified_against_image"] += (" " + VER + " The verifier confirmed lines 5-8 as transcribed, that the age on line "
        "5 is 26 (the 6 matches the 6 of 36 on line 8; not 20), that 323 and 324 are the same sheet, and that the 1850 "
        "schedule has no relationship column.")

    s = S[IMG325]
    s["caption"] = ("SEARCH EVIDENCE 5 Sep 2026 · Chronicling America (Library of Congress) collection search filtered to "
                    "Indiana + city New Albany, display level Titles: two titles - 'Ohio Valley Worker : Official Paper of the "
                    "Federated Trades Council of Louisville, Trades and Labor Council of New Albany, Central Labor Union of "
                    "Jeffersonville ([Louisville, Ky.]) 1904-????' and 'The Weekly Review (New Albany, Ind.) 1881-188?'. The "
                    "panel's Display Level counts: All 12, Titles 2, Issues 2, Pages (Full Text) 8; the Date facet lists one "
                    "title per decade for the 1880s and the 1930s-1960s (title-level coverage, not issues). The issues view "
                    "of the same query (JSON API, not on this screenshot) lists the two digitized issues: Ohio Valley Worker "
                    "10 Sep 1904 and The Weekly Review 16 Apr 1881. Neither is 1875, 1889 or 1922.")
    s["citation"] += (" Issues view: the same URL with dl=issue&fo=json, viewed 5 Sep 2026 (two issues: sn2007058207/1904-09-10, "
                      "sn86058076/1881-04-16). The URL is recorded from the address bar; the screenshot shows the result panel only.")
    s["transcription"] += (" · Refine your results: Available Online 2 · All Items 2 · Display Level: All 12, Titles 2, Issues 2, "
                           "Pages (Full Text) 8 · Original Format: Newspaper 2 · Date: 1960 to 1969 (1), 1950 to 1959 (1), 1940 to "
                           "1949 (1), 1930 to 1939 (1), 1920 to 1929 (1), 1910 to 1919 (1), 1900 to 1909 (1), 1880 to 1889 (1) "
                           "[partly below the visible edge]")
    s = S[IMG326]
    s["caption"] += " The URL is recorded from the address bar; the screenshot shows the result panel and the four refinement chips."
    s["transcription"] += (" · [page furniture: LIBRARY OF CONGRESS header; Notice: LABOR DAY HOLIDAY: On Monday, Sept. 7, 2026 The "
                           "Library of Congress, including all reading rooms and exhibits will be closed to the public. Regularly "
                           "scheduled access resumes on Tuesday, Sept. 8.; Library of Congress > Digital Collections > Chronicling "
                           "America > Search; tabs About this Collection / Collection Items / All Digitized Titles / Datasets]")
    assert IMG327 not in S
    src.append({
      "id": IMG327, "image": IMG327, "thumb": "mediacat/327_t.jpg", "on_server": True,
      "caption": ("CAPTURED 5 Sep 2026 (night shift, lane A; FamilySearch viewer at zoom - the viewer would not pan to the top "
                  "margin, so the sheet was rotated 180 degrees on screen, captured, and rotated back) · 1850 U.S. CENSUS, the "
                  "HEADER of the same sheet as media/323 and media/324: 'SCHEDULE I.-Free Inhabitants in Jefferson Township in "
                  "the County of Henry State of Indiana enumerated by me, on the 2nd day of October 1850. John W. Grubbs Ass't "
                  "Marshal'; stamped 386; handwritten 771. Captured so the date, place and sheet number cited for household 42 "
                  "can be read; on media/323 alone they do not resolve."),
      "repository": ("FamilySearch, United States Census, 1850 (collection 1401638), DGS 004192455, image 438 of 629 (waypoint "
                     "viewer: Indiana > Henry > Jefferson, image 7 of 20), ark:/61903/3:1:S3HT-6LV9-WK6 (viewer screenshot at "
                     "zoom, 5 Sep 2026)"),
      "citation": S[IMG323]["citation"],
      "transcription": ("[State] SCHEDULE I.-Free Inhabitants in Jefferson Township in the County of Henry State [Marshal.] of "
                        "Indiana enumerated by me, on the 2nd day of October 1850. John W. Grubbs Ass't Marshal. 386 · 771 "
                        "[handwritten, above the stamp] · [column headings begin: The Name of every Person whose usual place of "
                        "abode on the first day of June, 1850, was in this family. · DESCRIPTION. · Profession, Occupation, or "
                        "Trade of each Male Person over 15 · Value of Real Estate · PLACE OF BIRTH, Naming the State, Territory, "
                        "... · Whether deaf and dumb, blind, insane, ...]"),
      "attached_to": [],
      "verified_against_image": "Orchestrator read at 2x, 5 Sep 2026; the enumerator's surname is read Grubbs (G-r-u-b-b-s).",
    })
    save("sources.json", src); print("sources: 322-326 corrected, 327 registered")

    # ------------------------------------------------------------------- events
    ev = load("events.json"); E = {e["event_id"]: e for e in ev}
    E["E0256"]["quote"] = ("DATE OF BIRTH 1848 (Month) June (Day) 22 [a separate heavier '1'-shaped stroke sits above the second "
                           "2] · AGE 64 years 6 months 9 days · BIRTHPLACE OF DECEASED Ha[??]ry Co Ind")
    E["E0256"]["basis"] = (
        "Date of birth and birthplace as stated on his own death certificate by the informant (Margret Birkinbine); "
        "secondary information on a death record, so PROBABLE. Arithmetic: 22 Jun 1848 to 31 Dec 1912 is 64 years 6 "
        "months 9 days, exactly the age the certificate states; a separate heavier '1'-shaped stroke sits above the second "
        "2 of the day, and the arithmetic is what settles the day as 22 (12 Jun would give 19 days). The county word after "
        "'BIRTHPLACE OF DECEASED' is H, a, two or three letters lost in an ink blot, minims, then r or y: not resolved by "
        "the orchestrator or the verifier; Ancestry's indexer read it 'Hungary Co'; the same hand wrote 'Heny Co Ind' and "
        "'Henry Co' for his parents' birthplaces on the same paper. 'Co Ind' is faint; the state Indiana is what every "
        "census gives for him. The 1850 sheet (media/324) has him aged 2: reckoned by the official census day, 1 Jun 1850, "
        "that is 2 Jun 1847 - 1 Jun 1848, three weeks short of 22 Jun 1848; reckoned by the enumeration date, 2 Oct 1850, "
        "it is 3 Oct 1847 - 2 Oct 1848 and includes it. A census age is what a household member told the enumerator; the "
        "certificate's day-precise date with matching age arithmetic stands, and the three-week tension is recorded here, "
        "not smoothed.")
    E["E0256"]["read_by"] += " " + VER
    E["E0257"]["quote"] = ("FULL NAME Nathaniel Birkinbine · NAME OF FATHER David B[irkinbine] · BIRTHPLACE OF FATHER Heny Co Ind · "
                           "MAIDEN NAME OF MOTHER [S/L]ara[h] [C/L/G]a[??] [read 'Sarah Carr' by the orchestrator] · BIRTHPLACE OF "
                           "MOTHER Henry Co  ||  1850 census, Jefferson Twp., Henry Co., Ind.: 42 42 David Birkinbine 26 m w Farmer "
                           "[blank] Ohio / Sarah Ann [ditto] 23 f w [blank] [blank] Ind / Nathaniel [ditto] 2 m w [blank] [blank] [ditto]")
    E["E0257"]["basis"] = E["E0257"]["basis"].replace(
        "Census, ink: 'David Birkinbine' read by both blind readers",
        "THE VERIFIER (a fresh opus reader, 5 Sep 2026) resolved on the certificate 'David' with the surname initial B and "
        "nothing after it, and for the mother '[S/L]ara[h]' with a surname initial C, L or G and nothing after it. So the "
        "pencil certificate, read by four readers, yields with agreement: father DAVID B..., mother [S/L]ARA[H] [C/L/G]...; "
        "the full spellings 'Birkinbine' and 'Carr' are the orchestrator's read and the indexer's. Census, ink: 'David "
        "Birkinbine' read by both blind readers")
    E["E0257"]["note"] += (" The certificate's naming of the parents is secure as to the father's given name and surname "
                           "initial and the mother's given name; the census supplies the surname Birkinbine in a clear ink "
                           "hand for the same David-Sarah-Nathaniel household. The maiden name Carr is PROBABLE (E0266).")
    E["E0257"]["read_by"] += " " + VER
    E["E0259"]["quote"] = rep(E["E0259"]["quote"], "DIVORCED Maried", "DIVORCED maried")
    E["E0259"]["basis"] = rep(E["E0259"]["basis"], "Certificate: 'Maried'.", "Certificate: 'maried' (lower-case m, one r).") \
        .replace("Informant 'Margret Birkinbine', Alexandria;", "Informant 'Margret Birkinbine' (the address line is faint pencil: an A and an l resolve, the rest does not);")
    E["E0259"]["read_by"] += " " + VER
    E["E0260"]["quote"] = "OCCUPATION OF DECEASED [F/L]armer"
    E["E0260"]["basis"] = ("OCCUPATION OF DECEASED: read 'Farmer' by the orchestrator at 3x on the full-resolution capture (a "
                           "flourished capital); the verifier read '[F/L]armer' - the capital serves for F and L in this hand "
                           "and it could not settle it. As a blind control on the 1568-px stitch the same word was read "
                           "'Lardner' by two readers and 'Fa[?]t[?]er' by a third. Graded PROBABLE. The 1880 census "
                           "(media/227) has him 'farmer'.")
    E["E0260"]["read_by"] += " " + VER
    for eid in ("E0261", "E0263"):
        e = E[eid]
        if IMG327 not in e["source_ids"]: e["source_ids"].append(IMG327)
        e["single_source_reason"] = ("media/323, media/324 and media/327 are one census sheet (whole, detail and header): a "
                                     "single witness, the enumeration itself, which is the record of the household.")
        e["basis"] += (" The date and place come from the sheet's header, read on the zoomed capture media/327: 'Jefferson "
                       "Township in the County of Henry State of Indiana enumerated by me, on the 2nd day of October 1850. "
                       "John W. Grubbs Ass't Marshal', sheet stamped 386.")
        e["read_by"] += " " + VER + " Header read on media/327 at 2x by the orchestrator."
    E["E0262"].update({"date": "1823/1824", "date_precision": "range"})
    E["E0262"]["basis"] = ("Age 26 on the sheet. Reckoned by the official census day (1 Jun 1850) that is a birth between 2 Jun "
                           "1823 and 1 Jun 1824; reckoned by the enumeration date on the header (2 Oct 1850, media/327), 3 Oct "
                           "1823 - 2 Oct 1824. Either way 1823/1824, carried as that range; his own later record will refine it. "
                           "Birthplace Ohio is the enumerator's entry; the 1912 certificate's informant said 'Heny Co Ind' (C052).")
    E["E0262"]["read_by"] += " " + VER
    E["E0264"].update({"date": "1826/1827", "date_precision": "range"})
    E["E0264"]["basis"] = ("Age 23 on the sheet. Reckoned by the official census day (1 Jun 1850) that is a birth between 2 Jun "
                           "1826 and 1 Jun 1827; by the enumeration date (2 Oct 1850), 3 Oct 1826 - 2 Oct 1827. Either way "
                           "1826/1827, carried as that range. Born Indiana per the enumerator; the 1912 certificate's informant "
                           "said 'Henry Co' (E0266) - the two agree on the state.")
    E["E0264"]["read_by"] += " " + VER
    E["E0265"]["quote"] = "NAME OF FATHER David B[irkinbine] · BIRTHPLACE OF FATHER Heny Co Ind"
    E["E0265"]["read_by"] += " " + VER
    E["E0266"]["quote"] = "MAIDEN NAME OF MOTHER [S/L]ara[h] [C/L/G]a[??] [read 'Sarah Carr' by the orchestrator] · BIRTHPLACE OF MOTHER Henry Co"
    E["E0266"]["basis"] = ("MAIDEN NAME OF MOTHER and BIRTHPLACE OF MOTHER 'Henry Co' on her son Nathaniel's 1912 death "
                           "certificate, informant Margret Birkinbine; secondary information: PROBABLE. The pencil name is read "
                           "'Sarah Carr' by the orchestrator at 3x; the blind reader who passed controls read '[S/L]ara[h] "
                           "Le[g?]i[s?]'; the verifier read '[S/L]ara[h]' and a surname initial C, L or G with nothing after "
                           "it; Ancestry's indexer read 'Larah Carr'. The maiden name Carr therefore rests on the orchestrator's "
                           "read and the index, and is carried as PROBABLE until her own record (a marriage record in Henry "
                           "County, c. 1845-48) settles it.")
    E["E0266"]["read_by"] += " " + VER
    E["E0255"]["basis"] = E["E0255"]["basis"].replace("died Dec. 31 1912 at 2 P.M., Boone Township, Madison County;",
        "died Dec. 31 1912 at 2 P.M., Madison County, Township field '[scrawled word beginning B, overwritten] Boone';")
    E["E0255"]["read_by"] += " " + VER + " The verifier confirmed the date, the hour, the cause lines and the age arithmetic."
    E["E0258"]["quote"] = rep(E["E0258"]["quote"], "UNDERTAKER W. A. Heritage", "UNDERTAKER W. [A/S]. Heritage")
    E["E0258"]["basis"] = rep(E["E0258"]["basis"], "Undertaker W. A. Heritage, Alexandria,", "Undertaker W. [A/S]. Heritage, Alexandria,")
    E["E0258"]["read_by"] += " " + VER + " The verifier confirmed that the burial year's last digit is the 2 of this hand."
    save("events.json", ev); print("events: E0255-E0266 corrected")

    # ----------------------------------------------------------------- readings
    crop.record(IMG322, fr322(1230,1540,2300,1690), 3, "Ha[??]ry Co Ind [county word not resolved; 'Co Ind' faint]", "E0256-bpdeceased",
                note="BIRTHPLACE OF DECEASED, pencil. Box widened 5 Sep 2026 after the verifier found 'Ind' outside the first crop; image re-opened.")
    crop.record(IMG322, fr322(1230,1650,2220,1810), 3, "David B[irkinbine] [orchestrator 'David Birkinbine'; blind: fable 'David B[a/u][r/n]?[k/h]??[t/d]??', opus 'David [surname unresolvable]'; verifier 'David B' + unresolved]", "E0257-father",
                note="NAME OF FATHER, pencil. Box raised 5 Sep 2026 to include the ascenders (verifier); image re-opened. Engine target m322-father-name-fullres, tier B; surname unresolved to every reader but the orchestrator.")
    crop.record(IMG322, fr322(1250,1925,2050,2045), 3, "[S/L]ara[h] [C/L/G]a[??] [orchestrator 'Sarah Carr'; blind fable '[S/L]ara[h][+unresolved strokes] Le[g?]i[s?]'; verifier '[S/L]ara[h]' + C/L/G; opus VOID]", "E0257-mother",
                note="MAIDEN NAME OF MOTHER, pencil. Engine target m322-mother-name-fullres; fable passed controls (SINGLE), opus VOID on the Madison control; verifier could not resolve the surname.")
    crop.record(IMG322, fr322(1230,1800,2300,1930), 3, "Heny Co Ind", "E0265-bpfather",
                note="BIRTHPLACE OF FATHER, pencil, faint. Box widened 5 Sep 2026 to include 'Ind' (verifier); image re-opened.")
    crop.record(IMG322, fr322(980,900,2300,1300), 1.5, "1848 / June / 22 [a separate heavier '1'-shaped stroke above the second 2] / 64 years 6 months 9 days", "E0256-dob",
                note="DATE OF BIRTH and AGE fields; the year 1848 is written left of the (Month) label; the stray stroke above the day noted by the verifier.")
    crop.record(IMG322, fr322(980,1280,2300,1560), 1.5, "maried / Nathaniel Birkinbine", "E0259-marital",
                note="Marital status (lower-case m, one r) and NAME OF HUSBAND OR WIFE (carries the deceased's own name).")
    crop.record(IMG322, fr322(1230,2170,2000,2290), 3, "[F/L]armer [orchestrator: Farmer]", "E0260-occupation",
                note="OCCUPATION OF DECEASED; the capital serves for F and L in this hand (verifier); the word failed as a blind control on the low-resolution stitch.")
    crop.record(IMG322, fr322(2300,2270,3800,2760), 1.4, "Parkview / Jan 3 191[2] / W. [A/S]. Heritage / 1309 / Alexandria / Yes", "E0258-burial",
                note="Burial block; the burial year's last digit reads 2 (sic); the undertaker's second initial A or S.")
    crop.record(IMG327, fr327(0,20,984,110), 2, "Jefferson Township / County of Henry / State of Indiana / 2nd day of October 1850 / John W. Grubbs Ass't Marshal / 386 / 771", "E0261-header",
                note="Sheet header on the zoomed capture; gives the date and place cited for household 42.")
    print("readings: 9 re-recorded/added")

    # ---------------------------------------------------------------- negatives
    ng = load("negatives.json"); n = next(x for x in ng if x.get("negative_id") == "N040")
    n["where"] = n["where"].replace(
        "CA holds two New Albany-tagged titles, The Weekly Review (one issue, 16 Apr 1881, read in full, two unrelated Moores, "
        "no Barnaby) and the Ohio Valley Worker (a Louisville labor sheet, 1904 onward, one issue), and no Madison County title "
        "(media/325, media/326).",
        "CA holds two New Albany-tagged titles (media/325: Titles 2, Issues 2, Pages (Full Text) 8), The Weekly Review "
        "(digitized issue 16 Apr 1881, read in full by the subagent, two unrelated Moores, no Barnaby) and the Ohio Valley "
        "Worker (a Louisville labor sheet; its one digitized issue is 10 Sep 1904, per the issues view of the same query), "
        "and no Madison County title (media/326). The issue dates are from the JSON issues view, not from the screenshots.")
    save("negatives.json", ng); print("negatives: N040 corrected")

    # ------------------------------------------------------------- post-checks
    # every multi-line replacement above is silent if its target is missing; prove each landed.
    src2 = {x["id"]: x for x in load("sources.json")}
    ev2 = {x["event_id"]: x for x in load("events.json")}
    ng2 = next(x for x in load("negatives.json") if x.get("negative_id") == "N040")
    checks = [
        ("'1'-shaped stroke sits above the second 2 of the day" in src2[IMG322]["caption"], "322 caption: birth-day stroke"),
        ("overwritten] Boone', book mark 50" in src2[IMG322]["caption"], "322 caption: township"),
        ("Ha[??]ry Co Ind' (H, a, two or three letters" in src2[IMG322]["caption"], "322 caption: birthplace word"),
        ("Elizabeth 3; the surname is written on line 1" in src2[IMG323]["caption"], "323 caption: Swope line"),
        ("Elizabeth 3; the surname is written on line 1" in src2[IMG324]["caption"], "324 caption: Swope line"),
        ("both read on the header zoom media/327" in src2[IMG323]["citation"], "323 citation"),
        ("both read on the header zoom media/327" in src2[IMG324]["citation"], "324 citation"),
        ("John W. Grubbs Ass't Marshal · 386 [stamped]" in src2[IMG323]["transcription"], "323 transcription"),
        ("THE VERIFIER (a fresh opus reader" in ev2["E0257"]["basis"], "E0257 basis"),
        ("the address line is faint pencil" in ev2["E0259"]["basis"], "E0259 basis"),
        ("overwritten] Boone'" in ev2["E0255"]["basis"], "E0255 basis"),
        ("its one digitized issue is 10 Sep 1904" in ng2["where"], "N040 where"),
    ]
    bad = [name for ok, name in checks if not ok]
    assert not bad, "post-check failed: " + ", ".join(bad)
    print("post-checks: all", len(checks), "landed")

if __name__ == "__main__":
    main()
