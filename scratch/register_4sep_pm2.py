# -*- coding: utf-8 -*-
"""4 Sep PM registration part 2 — events E0233-E0244, persons, readings, conflicts, negatives."""
import hashlib
import io
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)

M294 = "media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg"
M295 = "media/295_Stephens_1930_census_second_family_NewAlbany.jpg"
M296 = "media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg"
M298 = "media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg"
M299 = "media/299_1880_census_Brunton_NoahL_Louisa_James_Ada_Gilbert_Clay_DecaturIN.jpg"
M300 = "media/300_1910_census_SamWalker_LittleHickman_JessamineKY.jpg"
M301 = "media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg"
M302 = "media/302_Mechenried_marriages_1725-26_03159_04_0027.jpg"
M303 = "media/303_Mechenried_marriages_1720-21_03159_04_0022.jpg"
M304 = "media/304_Mechenried_marriages_1721-22_03159_04_0023.jpg"


def sha_of(name):
    return hashlib.sha256(open(os.path.join(WS, "snap", "main", "media", os.path.basename(name)), "rb").read()).hexdigest()[:16]


# ---------------- events ----------------
E = json.load(open(WS + r"\record\events.json", encoding="utf-8"))
eids = {e["event_id"] for e in E}


def add_event(eid, **kw):
    if eid not in eids:
        E.append(dict(event_id=eid, **kw)); eids.add(eid); print("event:", eid)


add_event("E0233",
 type="marriage", person_ahn=1320, person_name="Joannes Brünner (the shepherd?) — see C047",
 date="1718-10-10", date_precision="day", place="Mechenried (register); groom of Burg[?]ach",
 source_ids=[M301], confidence="PROBABLE", reading_id="E0233-03159-breuner-marriage",
 basis=("Mechenried marriage register, left page of frame 04_0021 (the whole year 1718: its entries end where the "
   "right page's read 'Anno 1719' heading begins). Decisive opus read, controls passed, letter-by-letter: groom "
   "JOANNES BREUNER (e-u diphthong, no umlaut, single n), 'honestus juvenis, p.t. pastoris in Burg[?]ach' — a young "
   "man, of/in the current shepherd in Burg...ach; son of JOANNIS BREUNER and BARBARA of [?]inach. Bride MARGARETHA "
   "BAUERIN, daughter of GEORGIUS BAUER and the late CUNIGUNDA of Hop[f]a[r]th. Identity of the groom with ahn 1320 "
   "(the Humprechtshausen shepherd) is an INFERENCE — the only Joannes Bru-family groom in the read 1715-1730 "
   "window; his bride Margaretha matches the 1749-entry mother Margaretha and the Familienbuch index household "
   "'Johannes/Margareth' (E0232); if it holds, slots 2640-2641 = Joannis Breuner + Barbara. Filed as C047."),
 quote=("10 Octobris — Copulati sunt honestus Juvenis Joannes BREUNER, p.t. pastoris in Burg[?], filius Joannis "
   "Breuner et Barbarae coniugis ex [?]inach; et Margaretha Bauerin, filia Georgii Bauer et Cunigundae p.m. ex "
   "Hop[f]a[r]th; testes Jacobus Marg[?] Sartor in Burg[?], Jacobus K[i]rsch[?]in, et [?]Schauer"),
 note=("Year 1718 by register structure (the 'Anno 1719' heading was read mid-frame, right page, AFTER its Oct-Nov "
   "entries close the left page's year). 'Burg[?]ach' interior letters unresolvable at 2x — Burgpreppach is a "
   "candidate but NOT asserted. Surname spelled BREUNER here vs Brünner in 1749/1751 — normal variant; identity is "
   "the open question, not the spelling."),
 read_by="controlled engine: band g12-03159_04_0021-L3 + decisive g12d-0421L3-breuner + g12d-0421-ptphrase (controls passed each)")

add_event("E0234",
 type="marriage", person_ahn=None, person_name="Joannes Brünnlein (collateral Bru-family)",
 date="1725-11-30", date_precision="day", place="Mechenried",
 source_ids=[M302], confidence="PROBABLE", reading_id="E0234-03159-brunnlein-marriage",
 basis=("Decisive opus read, controls passed: 30 9bris, the LAST entry of 1725 immediately above the 1726 heading. "
   "Groom Joannes BRÜNNLEIN, legitimate son of the praiseworthy Melchior Brünnlein and the late Eva of Beims[?]; "
   "bride Rosina BRÜCKNERIN, legitimate daughter of the venerable Melchior Brückner and Katharina. A DISTINCT "
   "surname from Brünner — this closes the window's only other Joannes Bru- candidate as NOT the shepherd (his "
   "bride is Rosina, not Margaretha/Maria). Attribute-grade collateral."),
 quote=("30 9bris — Copulatus est honestus adolescens Joannes Brünnlein, filius legit. praehon. viri Melchioris "
   "Brünnlein et Evae p.m. ex Beims[?], cum pudica virgine Rosina Brücknerin, filia legit. ven. Melchioris "
   "Brückner et Katharinae coniugum. Testes: Joannes Strobel (Beims[?]) et Joannes [K?/R?]itzinger"),
 note=("Cross-link: the Brückner in-laws are plausibly the same family as the 5 May 1721 Sebastianus "
   "Brüchner/Brückner entry (E0235) — same parish, same era; not asserted as the same household."),
 read_by="controlled engine: decisive g12d-0427L1L2-joannes-full (controls passed)")

add_event("E0235",
 type="index_entry", person_ahn=None, person_name="Collateral Bru-adjacent entries, Mechenried 1720-1722",
 date=None, date_precision=None, place="Mechenried",
 source_ids=[M303, M304], confidence="PROBABLE",
 basis=("Band reads from the 60-band sweep (all controls passed, tier SINGLE, no decisive re-read): (1) frame "
   "04_0023, 5 May 1721 — Sebastianus Brüchner (B-r-ü-c-h-n-e-r, alt. Brückner) × Barbara [R/W]ollingerin; (2) "
   "frame 04_0023, 29 Sept — Henricus [G/B][al/ru]tner, filius Jacobi (same unresolved surname), × Margarita filia "
   "Balthasaris Dollneri/Zollneri; (3) frame 04_0022, Maius — Johannes Georgius, ludimagistri filius, surname "
   "UNRESOLVABLE (opus retry: unresolvable; first letter B or P, Bru- possible but unproven). Filed so the window's "
   "Bru-adjacent material is on the record, not just in scratch."),
 quote=("(1) '5 [Mayi?] — Sebastianus Brüchner (B-r-ü-c-h-n-e-r) + Barbara [R/W]ollingerin' || (2) '29 Septembris — "
   "Henricus [G/B][al/ru]tner filius Jacobi [eidem] × Margarita filia Balthasaris Dollneri/Zollneri' || (3) 'Maius — "
   "Johannes Georgius [B?/P?- unresolvable] ludimagistri filius'"),
 note=("None of these three extends any link. Item (3)'s surname is illegible at every magnification tried — "
   "illegible is the finding. A same-page exemplar crop (rule 26c new-evidence route) is the re-read path."),
 read_by="controlled engine band reads g12-03159_04_0023-L1, g12-03159_04_0023-L3, g12-03159_04_0022-L1 + g12d-0422L1-brupass")

add_event("E0236",
 type="birth", person_ahn=22, person_name="Harry Stephens",
 date="1871-04-01", date_precision="day", place="New Albany, Floyd County, Indiana",
 source_ids=[M294, "ancestry:60901-harry-stephens-ss5"], confidence="PROBABLE",
 basis=("Day and place from his OWN Social Security application index entry (1 Apr 1871, New Albany; Ancestry 60901 "
   "— index, no image). Month/year corroborated ON THE IMAGE by the 1900 census (b. Apr 1871, media/294, engine-"
   "verified am-1900-q3) and by the 1880 census age 8 (media/296, index-read). Previously the card carried 1871-1957 "
   "with confidence LEAD and a same-name-trap note; N023 is now REVERSED (see E0237) and the dates rest on records."),
 quote="SS-5 index: 'Birth Date 1 Apr 1871 · Birth Place New Albany, Indiana' || 1900 census image: 'Harry Stephens, b. Apr 1871, Indiana'",
 note=None, read_by="index read 4 Sep 2026 + census image engine verification am-1900-q3")

add_event("E0237",
 type="death", person_ahn=22, person_name="Harry Stephens",
 date="1957-04-14", date_precision="day", place="New Albany, Floyd County, Indiana",
 source_ids=["ancestry:60716-harry-stephens-1957-death", "ancestry:60901-harry-stephens-ss5"],
 confidence="PROBABLE",
 basis=("Indiana death certificate index (Ancestry 60716:3274414): d. 14 Apr 1957 New Albany, aged 86, married; "
   "b. 1 Apr 1871 New Albany — the SAME birth date as his own SS-5 application (60901:9017388). N023 (3 Sep) had "
   "called this man a different Harry Stephens; that separation is REVERSED: the 1900 census (media/294) places OUR "
   "Harry x Rebecca x May x Harry N. in New Albany Ward 6 — same city, same ward, same West-7th/10th streets as "
   "the 1871-born man's 1880 childhood and 1930 households. One man, two families (see E0239). Certificate image "
   "not yet pulled (image_pending source)."),
 quote="Death cert index: 'Harry Stephens · d. 14 Apr 1957 New Albany · age 86 · married · b. 1 Apr 1871 New Albany · father William Stephens · spouse Mrs. Margaret Stephens'",
 note=("The reversal evidence: 1900 census household (E0238) + SS-5 birthdate agreement + 1930 second family "
   "(E0239) + Esther Salkeld obit naming parents Harry+Margaret and half-siblings matching Harry N.'s obit "
   "(media/273). The Hugh A. + Artamesia candidate-parents lead for Harry is DEAD: both SS-5 and the "
   "death certificate name his father WILLIAM."),
 read_by="index reads 4 Sep 2026; certificate image pull is the named route to raise this to CONFIRMED")

add_event("E0238",
 type="household", person_ahn=22, person_name="Harry Stephens",
 date="1900-06", date_precision="month", place="New Albany Ward 6, Floyd County, Indiana (68 West 10th St, dw.116 fam.123)",
 source_ids=[M294], confidence="CONFIRMED", reading_id="E0238-1900-stephens-household",
 basis=("1900 census page, tile-captured at native resolution, engine-verified (am-1900-q3, controls passed): "
   "household confirmed at dwelling 116 family 123."),
 quote=("Harry Stephens head W M b. Apr 1871 age 29 m.1896 4y b.Indiana father b.ENGLAND mother b.Indiana "
   "[index reads Pennsylvania for mother — difference noted] catcher rolling mill | Rebecca A. wife W F age 23 "
   "m.1896 4y | May dau W F age 3 b.Indiana | Harry N. son W M age 4/12 b.Indiana"),
 note=("This is the ONE-MAN PROOF: our Harry x Rebecca family living in New Albany — the city where the 1871-born "
   "Harry spends his whole documented life. Mother-birthplace: image reads Indiana, index reads Pennsylvania; "
   "the 1880 household gives his mother Filinda b. Ohio — informant variance, not forced."),
 read_by="controlled engine am-1900-q1 + am-1900-q3 (controls passed; q3 decisive)")

add_event("E0239",
 type="household", person_ahn=22, person_name="Harry Stephens",
 date="1930-04", date_precision="month", place="New Albany Ward 6, Floyd County, Indiana (7 West Seventh St, dw.381 fam.422)",
 source_ids=[M295], confidence="CONFIRMED", reading_id="E0239-1930-stephens-household",
 basis=("1930 census page, tile-captured, engine-verified in THREE concordant crop reads (am-1930-t1/t2/t3, "
   "controls passed each): household at dwelling 381 family 422."),
 quote=("Harry Stephens head M W 58 b.Indiana (age at first marriage 19 per index) fireman laborer | Anna wife "
   "F W 23 b.Indiana | Frank son M 13 | Mary Lee dau F 8 | Wm E son M 2 | Grant son M 0 — all children b.Indiana"),
 note=("The SECOND FAMILY in the censuses: wife Anna (23) in 1930 — Margaret (per the 1957 death certificate "
   "index) may precede or succeed her; Esther Salkeld's 2021 obit (parents Harry+Margaret; siblings Walter 'Buddy', "
   "Jerry, Nettie Luckett; deceased Bill, Grant, Mary) and Harry N.'s 1983 obit (half-brothers Bill and Harry 'Bud', "
   "half-sisters Nettie of New Albany and [?]antine of California) reconcile with these rows: Bill=Wm E, Grant, "
   "Mary=Mary Lee/Mary Brown. The 13-year-old Frank here is plausibly a HALF-brother of May's Frank (Concord CA) — "
   "two Franks, do not conflate."),
 read_by="controlled engine am-1930-t1/t2/t3 (controls passed; concordant)")

add_event("E0240",
 type="household", person_ahn=44, person_name="William H. Stephens (Harry's father — PROBABLE, see note)",
 date="1880-06", date_precision="month", place="New Albany, Floyd County, Indiana (Lower Seventh St, dw.91)",
 source_ids=[M296], confidence="PROBABLE",
 basis=("1880 census index (household list + relationship column), image tile-captured but row-level engine "
   "verification still owed (six crop reads unresolvable at tested geometry). Head Wm. H. Stephen, 50, b. ENGLAND; "
   "wife Filinda, 47, b. OHIO; children U. S. Grant 16, C. P. Morton 13, Bessie 10, Harry 8 — the last being OUR "
   "Harry (ahn 22) in his childhood household, on the same Lower Seventh Street where he lives in 1930. The "
   "parents' names are INDEPENDENTLY stated by Harry's own SS-5 application (father William G Stephens, mother "
   "Felinda Johnson) — two records agreeing. Link grade PROBABLE pending row-level verification; ahn slots 44/45 "
   "stay empty per policy."),
 quote=("Wm. H. Stephen self 50 b.England | Filinda wife 47 b.Ohio | U. S. Grant Stephen son 16 | C. P. Morten "
   "Stephen son 13 | Bessie Stephen dau 10 | Harry Stephen son 8"),
 note=("SS-5 middle initial G vs census Wm. H. — variant initial, not forced. NAMED FOLLOW-UP: tighter crops of "
   "media/296 (full-width vertical bands at ~1.5x) to verify rows, then the slots can be confirmed."),
 read_by="Ancestry index read 4 Sep 2026; SS-5 index cross-check; row-level engine verification pending")

add_event("E0241",
 type="obituary", person_ahn=22, person_name="Harry Stephens (second family, via daughter Esther)",
 date="2021-08-05", date_precision="day", place="Clarksville, Indiana (b. New Albany)",
 source_ids=["fs:obit-esther-salkeld-2021"], confidence="PROBABLE",
 basis=("Esther L. Salkeld's obituary (FS obit index, full text read in-session 4 Sep 2026): born 22 Oct 1932 New "
   "Albany 'to the late HARRY AND MARGARET STEPHENS'; siblings Walter 'Buddy' Stephens, Jerry Stephens, Nettie "
   "Luckett; predeceased by brothers Bill and Grant Stephens and sister Mary Brown. Cross-corroborates Harry N.'s "
   "1983 obit half-sibling list and the 1930 census rows (E0239). Filed as the second-family document."),
 quote="\"born October 22, 1932 in New Albany, Indiana to the late Harry and Margaret Stephens ... preceded in death by ... two brothers, Bill Stephens and Grant Stephens; and a sister, Mary Brown ... siblings, Walter Buddy Stephens, Jerry Stephens and Nettie Luckett\"",
 note="No image in the FS obit index collection; transcription is the full obit text, read 4 Sep 2026.",
 read_by="in-session full-text read, 4 Sep 2026")

add_event("E0242",
 type="household", person_ahn=52, person_name="Noah L. Brunton",
 date="1880-06", date_precision="month", place="Clay Township, Decatur County, Indiana (ED 56, sh.324C)",
 source_ids=[M299], confidence="CONFIRMED", reading_id="E0242-1880-brunton-household",
 basis=("1880 census, FS viewer capture at 4x, engine-verified (am-1880-brunton, controls passed): all five rows "
   "read on the image. Noah's wife is NAMED — LOUISA, b. Ohio — a new person for the Brunton block; Gilbert (ahn "
   "26) sits in his childhood household at age 12; brother James (the 1921-obit lead) is IN the household."),
 quote=("Noah L. Brunton head M 52 b.Indiana | Louisa wife F 44 b.OHIO | James F. son M 21 b.Indiana farm laborer "
   "| Ada M. dau F 14 b.Indiana at home | Gilbert A. son M 12 b.Indiana at home"),
 note=("Noah's own birthplace column unresolvable on the capture (index: Indiana). Louisa-to-Gilbert mother-link is "
   "one structural step (wife of head, Gilbert son of head) — filed PROBABLE on the person, ahn 53 stays empty."),
 read_by="controlled engine am-1880-brunton (controls passed)")

add_event("E0243",
 type="household", person_ahn=None, person_name="Samuel Walker (P0174)",
 date="1910-04", date_precision="month", place="Little Hickman, Jessamine County, Kentucky (sh.4A)",
 source_ids=[M300], confidence="CONFIRMED", reading_id="E0243-1910-samwalker-household",
 basis=("1910 census, FS viewer capture, engine-verified (am-1910-samwalker, controls passed): 8 members "
   "confirmed matching the index. Documents Samuel's sons (the queue item): Walter 15, Ellie 13, Louis 6 — with "
   "sisters Ella, Clarrie, Ethel and wife Bettie."),
 quote=("Sam Walker head 42 m1 b.Kentucky [father b.Tennessee per INDEX; image column unresolvable] | Bettie wife "
   "38 | Ella dau 16 | Walter son 15 | Ellie son 13 | Clarrie dau 8 | Louis son 6 | Ethel dau 2 — all b.Kentucky"),
 note=("The father-b.-Tennessee datum is INDEX-grade (PROBABLE attribute; feeds the William W. Walker origin "
   "question — his son's informant said Tennessee; do not resolve silently."),
 read_by="controlled engine am-1910-samwalker (controls passed)")

add_event("E0244",
 type="marriage", person_ahn=34, person_name="William W. Walker",
 date="1855-06-28", date_precision="day", place="Jessamine County, Kentucky",
 source_ids=[M298, "fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index"], confidence="CONFIRMED",
 reading_id="E0244-1855-walker-murphy-register",
 basis=("The 1855 marriage now rests on the REGISTER IMAGE (captured 4 Sep 2026, closing the oldest image debt) "
   "plus the two index readings (FS 1804888 + Kentucky Marriages 1785-1979). Engine read of the image: 'Wm Walker "
   "x Mary Murphy, age 24 / age 2[0?], date June [28] 1855' — names and date confirmed on the document itself."),
 quote="Register image (FS film 3:1:3QSQ-G9XF-JYWZ img 99): 'Wm Walker · Mary Murphy · age 24 · age 2[0?] · June [28] 1855'",
 note=("Mary's second age digit unresolved at delivered zoom (index reads 22; image reads 2[0?]) — the C030 age "
   "question keeps both readings. Bondsman/consent columns unresolved; higher-zoom re-capture named."),
 read_by="controlled engine am-1855-walker-murphy (controls passed) + two prior index reads")

json.dump(E, io.open(WS + r"\record\events.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("events:", len(E))

# ---------------- persons ----------------
P = json.load(open(WS + r"\record\persons.json", encoding="utf-8"))
pids = {p.get("id") for p in P}

def add_person(pid, **kw):
    if pid not in pids:
        P.append(dict(id=pid, **kw)); pids.add(pid); print("person:", pid, kw.get("name"))

# William H./G. Stephens — father of Harry (ahn 22). PROBABLE link (SS-5 index + 1880 census index; row verification pending).
add_person("P0177",
 ahn=[], name="William H. Stephens (SS-5: William G Stephens)",
 living=False, life_string="~1830 England – ?",
 life_parsed={"birth_year": 1830, "death_year": None},
 father_id=None, mother_id=None, confidence="PROBABLE",
 source_ids=[M296, "ancestry:60901-harry-stephens-ss5"],
 notes=["4 SEP 2026 — FATHER OF HARRY STEPHENS (ahn 22), named by Harry's OWN SS-5 application (index: father "
   "William G Stephens) and head of the 1880 New Albany household where Harry (8) is son (dw.91, Lower Seventh St; "
   "index-read, image held as media/296 pending row verification). Born ~1830 ENGLAND per that census; wife "
   "Filinda. Children: U. S. Grant, C. P. Morton, Bessie, Harry. AHN 44 stays EMPTY until the census rows verify "
   "or an SS-5 image is obtained (PROBABLE links do not extend the chart)."])

# Felinda (Johnson) Stephens — mother of Harry. PROBABLE.
add_person("P0178",
 ahn=[], name="Felinda 'Filinda' (Johnson) Stephens",
 living=False, life_string="~1833 Ohio – ?",
 life_parsed={"birth_year": 1833, "death_year": None},
 father_id=None, mother_id=None, confidence="PROBABLE",
 source_ids=[M296, "ancestry:60901-harry-stephens-ss5"],
 notes=["4 SEP 2026 — MOTHER OF HARRY STEPHENS (ahn 22) per his OWN SS-5 application (index: mother Felinda "
   "Johnson) and the 1880 New Albany household wife-column (Filinda, 47, b. Ohio). 1900 census of Harry gives "
   "mother b. Pennsylvania (image) / Indiana (index) — informant variance, recorded not forced. AHN 45 stays EMPTY "
   "pending row verification (PROBABLE links do not extend the chart)."])

# Louisa — wife of Noah L. Brunton, mother of Gilbert (ahn 26). PROBABLE (structural one-step).
add_person("P0179",
 ahn=[], name="Louisa (—) Brunton",
 living=False, life_string="~1836 Ohio – ?",
 life_parsed={"birth_year": 1836, "death_year": None},
 father_id=None, mother_id=None, confidence="PROBABLE",
 source_ids=[M299],
 notes=["4 SEP 2026 — WIFE OF NOAH L. BRUNTON (ahn 52), image-verified on the 1880 census (media/299: Louisa, 44, "
   "b. Ohio, wife; Gilbert A. 12 in the household). Mother of James F. (1859), Gilbert A. (~1868), Ada M. (~1866). "
   "Maiden name unknown. AHN 53 stays EMPTY: mother-link to Gilbert is the census household structure (wife of "
   "head + son of head), one inferential step — PROBABLE, not chart-extending."])

# James F. Brunton — Gilbert's brother (the 1921-obit lead), CONFIRMED present in the household.
add_person("P0180",
 ahn=[], name="James F. Brunton",
 living=False, life_string="June 1859 – 1946",
 life_parsed={"birth_year": 1859, "death_year": 1946},
 father_id=None, mother_id=None, confidence="PROBABLE",
 source_ids=[M299, "fs:1900-census-james-brunton-MMBP-CNY"],
 notes=["4 SEP 2026 — THE 1921-OBIT LEAD LANDED: Gilbert's obituary (media/271) named 'brother James Brunton'; the "
   "1880 census (media/299, image-verified) shows James F. (21, farm laborer) in Noah L. Brunton's household with "
   "Gilbert (12). FS index trail: 1900 census Milford, Clay Twp, Decatur Co. (b. June 1859, wife Sarah E., m. "
   "1884 — ark 1:1:MMBP-CNY); 1910 Sand Creek (children Mabel, Frank...); FS tree LD5B-8FN gives 1859-1946. "
   "Relationship to Gilbert: household + obit agree (two sources)."])

# Ada M. Brunton — sister.
add_person("P0181",
 ahn=[], name="Ada M. Brunton",
 living=False, life_string="~1866 – ?",
 life_parsed={"birth_year": 1866, "death_year": None},
 father_id=None, mother_id=None, confidence="PROBABLE",
 source_ids=[M299],
 notes=["4 SEP 2026 — daughter in Noah L. Brunton's 1880 household (media/299, image-verified), age 14, at home. "
   "No further records pulled (one-search discipline)."])

# attach sources/notes to existing persons
for p in P:
    if p.get("ahn") == [22]:  # Harry Stephens
        for s in (M294, M295, M296, "ancestry:60901-harry-stephens-ss5", "ancestry:60716-harry-stephens-1957-death", "fs:obit-esther-salkeld-2021"):
            if s not in (p.get("source_ids") or []):
                p["source_ids"].append(s)
        p["confidence"] = "PROBABLE"
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — N023 REVERSED, ONE MAN: the 1900 census (media/294, engine-verified) places OUR Harry x "
         "Rebecca x May (3) x Harry N. (4/12) in New Albany Ward 6 — same city/ward/streets as the man who d. there "
         "14 Apr 1957 (cert index: b. 1 Apr 1871, father William, wife Margaret). His own SS-5 (index) names parents "
         "WILLIAM G STEPHENS + FELINDA JOHNSON; the 1880 census household (media/296, index-read) is Wm. H. Stephen "
         "(50, England) + Filinda (47, Ohio) + Harry (8). Two families: Rebecca Birkinbine (m. 1896; May, Harry N., "
         "Frank) then the New Albany family (Margaret per 1957 cert; Anna, 23, in the 1930 census) — children Frank "
         "(1917), Mary Lee (1922), Wm E 'Bill' (1928), Grant (1930), and per obits Walter 'Buddy', Jerry, Esther "
         "(1932-2021), Nettie (m. Luckett). Dates 1871-1957 were already on this card; they now rest on records "
         "(E0236/E0237). Hugh A.+Artamesia candidate-parents lead: DEAD.",
        ]
    if p.get("ahn") == [52]:  # Noah Brunton
        if M299 not in (p.get("source_ids") or []):
            p["source_ids"] = (p.get("source_ids") or []) + [M299]
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — HIS WIFE AND CHILDREN NAMED (1880 census, media/299, image-verified, Clay Twp. Decatur Co. "
         "IN): wife LOUISA (44, b. Ohio); children James F. (21), Ada M. (14), Gilbert A. (12). Wife's maiden name "
         "unknown; she is P0179, ahn 53 held PROBABLE (one structural step).",
        ]
    if p.get("ahn") == [26]:  # Gilbert Brunton
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — IN HIS CHILDHOOD HOUSEHOLD on the 1880 census (media/299, image-verified): Gilbert A., 12, "
         "son of Noah L. and Louisa Brunton, Clay Twp., Decatur Co., Indiana. Brother James F. (the obit lead) and "
         "sister Ada M. present.",
        ]
        if M299 not in (p.get("source_ids") or []):
            p["source_ids"] = (p.get("source_ids") or []) + [M299]
    if p.get("name") == "Samuel Walker" and p.get("id") == "P0174":
        if M300 not in (p.get("source_ids") or []):
            p["source_ids"] = (p.get("source_ids") or []) + [M300]
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — HIS 1910 HOUSEHOLD IMAGED AND VERIFIED (media/300, Little Hickman, Jessamine Co.): wife "
         "Bettie (38); children Ella (16), Walter (15), Ellie (13), Clarrie (8), Louis (6), Ethel (2). INDEX adds: "
         "Sam's father b. TENNESSEE — image column unresolvable at delivered zoom; a new datum on the William W. "
         "Walker origin question, PROBABLE, unresolved.",
        ]
    if p.get("ahn") == [34]:  # William W. Walker
        if M298 not in (p.get("source_ids") or []):
            p["source_ids"] = (p.get("source_ids") or []) + [M298]
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — THE 1855 MARRIAGE IMAGE DEBT CLOSED (media/298, FS film 3:1:3QSQ-G9XF-JYWZ img 99): 'Wm "
         "Walker x Mary Murphy, age 24 / age 2[0?], June [28] 1855' — the register page itself now backs E0244 "
         "beside the two indexes. Mary's second age digit unresolved on the image (index: 22).",
        ]
    if p.get("ahn") == [1320]:  # Joannes Brünner the shepherd
        if M301 not in (p.get("source_ids") or []):
            p["source_ids"] = (p.get("source_ids") or []) + [M301, M302]
        p["notes"] = (p.get("notes") or []) + [
         "4 SEP 2026 — GENERATION XII WINDOW FULLY READ (03159 frames 04_0021-0030, ~1718-1730, 60 controlled "
         "bands, controls passed on all): ONE candidate marriage for the shepherd stands — 10 Oct 1718, 'Joannes "
         "BREUNER, juvenis, p.t. pastoris in Burg[?]ach, son of Joannis Breuner and Barbara' x 'Margaretha Bauerin, "
         "daughter of Georgius Bauer and the late Cunigunda of Hopfach' (E0233 + media/301; decisive opus read). "
         "If the groom is ahn 1320 (C047 — strongly suggested: only Joannes Bru-groom in the window, bride "
         "Margaretha = the 1749-entry mother and the E0232 index household), then slots 2640-2641 = JOANNIS "
         "BREUNER + BARBARA. The window's other Joannes (30 Nov 1725, Joannes BRÜNNLEIN x Rosina Brückner, "
         "media/302) is a DIFFERENT family — closed. NOTE: the marriage to MARIA (ahn 1321, after 1749) is "
         "OUTSIDE this window by construction (E0232: Margaretha d. between 1749 and 1751); her entry sits in "
         "03159's later frames (04_0031+) or 03160's marriage section.",
        ]

json.dump(P, io.open(WS + r"\record\persons.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("persons:", len(P))

# ---------------- readings ----------------
R = json.load(open(WS + r"\record\readings.json", encoding="utf-8"))
rids = {r["reading_id"] for r in R}


def add_reading(rid, image, W, H, box, scale, text, note):
    if rid not in rids:
        x0, y0, x1, y1 = box
        R.append({"reading_id": rid, "image": image, "image_sha256": sha_of(image),
                  "box_fractional": [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)],
                  "scale": scale, "text_read": text, "note": note})
        rids.add(rid); print("reading:", rid)


add_reading("E0233-03159-breuner-marriage", M301, 3035, 2564, (0, 1702, 1528, 2554), 1,
 "10 Octobris — Copulati sunt honestus Juvenis Joannes BREUNER (letter-by-letter: B-r-e-u-n-e-r, e-u diphthong, "
 "single n), p.t. pastor[is?] in Burg[?]ach, filius Joannis Breuner et Barbarae coniugis ex [?]inach; et "
 "Margaretha Bauerin, filia Georgii Bauer et Cunigundae p.m. ex Hop[f]a[r]th; testes Jacobus Marg[?] Sartor in "
 "Burg[?], Jacobus K[i]rsch[?]in, et [?]Schauer.",
 "Band L3 (left page, y1702-2554) read at 1x (g12-03159_04_0021-L3) + decisive opus re-read (g12d-0421L3-breuner) "
 "+ phrase-level 2x (g12d-0421-ptphrase: 'p.t. pastor[?][?]', 'Burg'+ach ending, BREUNER vowels confirmed). "
 "Controls passed in every run. Year 1718 by register structure (E0233 note).")

add_reading("E0234-03159-brunnlein-marriage", M302, 3056, 2554, (0, 600, 1528, 1400), 1,
 "30 9bris (last entry of 1725, immediately above the 1726 heading) — Copulatus est honestus adolescens Joannes "
 "Brünnlein, filius legit. praehon. viri Melchioris Brünnlein et Evae p.m. ex Beims[?], cum pudica virgine Rosina "
 "Brücknerin, filia legit. ven. Melchioris Brückner et Katharinae coniugum. Testes: Joannes Strobel (Beims[?]) et "
 "Joannes [K?/R?]itzinger.",
 "Cross-band crop (y600-1400) decisive opus read g12d-0427L1L2-joannes-full; controls passed.")

add_reading("E0238-1900-stephens-household", M294, 3736, 3672, (0, 1836, 1868, 3672), 1,
 "Stephens household confirmed at dwell.116 fam.123 — Harry head / Rebecca A wife / May dau / Harry N son; Harry "
 "b. Apr 1871 Indiana, father b. England, mother b. Indiana [index: Pennsylvania].",
 "Quadrant q3 (x0-1868, y1836-3672) decisive; q1 concordant fragments. Engine am-1900-q1/q3, controls passed.")

add_reading("E0239-1930-stephens-household", M295, 4028, 2860, (1343, 0, 2685, 2860), 1,
 "Stephens household, dw.381 fam.422: Harry (M 58 head, Ind) / Anna (F 23 wife, Ind) / Frank (M 13 son) / Mary "
 "Lee (F 8 dau) / Wm E (M 2 son) / Grant (M 0 son). Occupation and Anna's parents unresolvable.",
 "Third t2 box recorded; t1 and t3 concordant (three crop reads, controls passed each).")

add_reading("E0242-1880-brunton-household", M299, 1734, 1052, (0, 0, 1734, 1052), 1,
 "Noah L. Brunton (52, Head) | Louisa (44, Wife, Ohio) | James F. (21, Son, Ind, farm laborer) | Ada M. (14, Dau, "
 "Ind, at home) | Gilbert A. (12, Son, Ind, at home). Noah's birthplace column unresolvable on this capture.",
 "FS viewer screenshot at 4x; engine am-1880-brunton, controls passed, all five rows verified.")

add_reading("E0243-1910-samwalker-household", M300, 1734, 1052, (0, 0, 1734, 1052), 1,
 "Sam Walker household confirmed — 8 members, names/ages matching the index (Sam 42, Bettie 38, Ella 16, Walter "
 "15, Ellie 13, Clarrie 8, Louis 6, Ethel 2). Sam's father-birthplace column possibly Tennessee, unresolvable at "
 "image scale.",
 "FS viewer screenshot; engine am-1910-samwalker, controls passed.")

add_reading("E0244-1855-walker-murphy-register", M298, 1734, 1052, (0, 0, 1734, 1052), 1,
 "Wm Walker × Mary Murphy, age 24 / age 2[0?], date June [28] 1855. Remaining columns (birthplace, residence, "
 "parents, officiant, bondsman) unresolvable at current zoom.",
 "FS viewer screenshot at 3x; engine am-1855-walker-murphy, controls passed. Higher-zoom re-capture is the named route.")

json.dump(R, io.open(WS + r"\record\readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("readings:", len(R))
