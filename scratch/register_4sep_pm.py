# -*- coding: utf-8 -*-
"""4 Sep afternoon session registration — batches A (German XII window) + B/C/D (American).

Everything below rests on engine reads logged in scratch/vision_test/engine/runs.json
(target ids cited per item) or on in-session index reads with the image captured.
German: 60-band sweep of 03159 frames 04_0021-0030 (1718-1729/30) + 5 decisive opus
reads. American: Stephens one-man resolution (1900 census = the proof), parents
William + Felinda via SS-5, Brunton household (Noah/Louisa/James/Ada/Gilbert),
Sam Walker 1910 household, 1855 marriage register image (debt closed), JJ 1908
negative with control, 61372 negative.
"""
import hashlib
import io
import json
import os

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)

def add_media(src, name):
    dst = os.path.join(WS, "snap", "main", "media", name)
    Image.open(src).convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]

def sha_of(name):
    return hashlib.sha256(open(os.path.join(WS, "snap", "main", "media", name), "rb").read()).hexdigest()[:16]

MEDIA = {
    "media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg": "scratch/stephens_1900_census.jpg",
    "media/295_Stephens_1930_census_second_family_NewAlbany.jpg": "scratch/stephens_1930_census.jpg",
    "media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg": "scratch/stephens_1880_census.jpg",
    "media/297_JessamineJournal_1908-12-04_p3_Walker_search_match.jpg": "scratch/browser_shots/jj_walker_notice_max.png",
    "media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg": "scratch/browser_shots/fs_img99_3x.png",
    "media/299_1880_census_Brunton_NoahL_Louisa_James_Ada_Gilbert_Clay_DecaturIN.jpg": "scratch/browser_shots/fs_1880_brunton_household_4x_doc.png",
    "media/300_1910_census_SamWalker_LittleHickman_JessamineKY.jpg": "scratch/browser_shots/fs_1910_samwalker_household.png",
    "media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg": "scratch/matricula/03159_04_0021.jpg",
    "media/302_Mechenried_marriages_1725-26_03159_04_0027.jpg": "scratch/matricula/03159_04_0027.jpg",
    "media/303_Mechenried_marriages_1720-21_03159_04_0022.jpg": "scratch/matricula/03159_04_0022.jpg",
    "media/304_Mechenried_marriages_1721-22_03159_04_0023.jpg": "scratch/matricula/03159_04_0023.jpg",
}
shas = {}
for name, src in MEDIA.items():
    if not os.path.exists(os.path.join(WS, "snap", "main", "media", os.path.basename(name))):
        shas[name] = add_media(src, os.path.basename(name))
        print("media written:", os.path.basename(name), shas[name])
    else:
        shas[name] = sha_of(name)
        print("media exists:", os.path.basename(name))

# ---------------- sources ----------------
S = json.load(open(WS + r"\record\sources.json", encoding="utf-8"))
have = {s["id"] for s in S}

def add_src(sid, **kw):
    if sid not in have:
        S.append(dict(id=sid, **kw)); have.add(sid); print("source:", sid)

add_src("media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg",
 image="media/294_Stephens_1900_census_Harry_Rebecca_May_HarryN_NewAlbany.jpg", thumb="mediacat/294_t.jpg", on_server=True,
 caption=("1900 U.S. census, New Albany Ward 6, Floyd Co., Indiana, 68 West 10th Street, dwelling 116 family 123 "
   "(roll 371, page 6, ED 71) — THE ONE-MAN PROOF: Harry Stephens (29, b. Apr 1871 Indiana, catcher rolling mill, "
   "father b. England, mother b. Indiana[; index reads Pennsylvania]) with wife Rebecca A. (23), daughter May (3), "
   "son Harry N. (4/12), married 1896, 4 years."),
 repository="NARA T623 roll 371 via Ancestry 7602 (tile capture 4 Sep 2026, native resolution)",
 citation="1900 U.S. Census, New Albany, Floyd, Indiana; roll 371, p.6, ED 71, dw.116 fam.123; Ancestry image 4118599_00487 captured 4 Sep 2026.",
 transcription=None, attached_to=["I87BC081AB4"],
 verified_against_image="Controlled engine reads am-1900-q1/q3 (controls passed; q3 decisive: household confirmed, dw.116 fam.123).")

add_src("media/295_Stephens_1930_census_second_family_NewAlbany.jpg",
 image="media/295_Stephens_1930_census_second_family_NewAlbany.jpg", thumb="mediacat/295_t.jpg", on_server=True,
 caption=("1930 U.S. census, New Albany Ward 6, Floyd Co., Indiana, 7 West Seventh Street, dwelling 381 family 422 "
   "(page 18A, ED 15, film 2340322) — Harry Stephens (58, head) with second wife Anna (23) and children Frank (13), "
   "Mary Lee (8), Wm E (2), Grant (0). The same W. Seventh street as his 1880 childhood home."),
 repository="NARA T626 roll 611 via Ancestry 6224 (tile capture 4 Sep 2026, native resolution)",
 citation="1930 U.S. Census, New Albany, Floyd, Indiana; p.18A, ED 0015, dw.381 fam.422; Ancestry image 4584682_01091 captured 4 Sep 2026.",
 transcription=None, attached_to=["I87BC081AB4"],
 verified_against_image="Controlled engine reads am-1930-t1/t2/t3 (controls passed; three concordant crop reads).")

add_src("media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg",
 image="media/296_Stephens_1880_census_WmH_Filinda_Harry_NewAlbany.jpg", thumb="mediacat/296_t.jpg", on_server=True,
 caption=("1880 U.S. census, New Albany, Lower Seventh Street, dwelling 91 (roll 277, page 377c, ED 76) — INDEX-READ, "
   "image held: Wm. H. Stephen (50, b. England, head), Filinda (47, b. Ohio, wife), children U. S. Grant (16), "
   "C. P. Morten (13), Bessie (10), Harry (8). Row-level engine verification still owed (crop geometry)."),
 repository="NARA T9 roll 277 via Ancestry 6742 (tile capture 4 Sep 2026, native resolution)",
 citation="1880 U.S. Census, New Albany, Floyd, Indiana; roll 277, p.377c, ED 76, dw.91; Ancestry image 4240585-00417 captured 4 Sep 2026.",
 transcription=None, attached_to=["I87BC081AB4"],
 verified_against_image="Index read 4 Sep (household list + relationships); row-level engine verification PENDING — named follow-up.")

add_src("media/297_JessamineJournal_1908-12-04_p3_Walker_search_match.jpg",
 image="media/297_JessamineJournal_1908-12-04_p3_Walker_search_match.jpg", thumb="mediacat/297_t.jpg", on_server=True,
 caption=("The Jessamine Journal (Nicholasville, Ky.), Friday 4 Dec 1908, page 3 — the paper's ONLY 'Walker' hit in "
   "the two issues after W.W. Walker's 23 Nov 1908 death: a school spelling-champion list ('Walker, K[?]'). NOT a "
   "death notice. Negative evidence for N032."),
 repository="Newspapers.com, The Jessamine Journal 21106 (viewer screenshot at ~1.9x native, 4 Sep 2026)",
 citation="The Jessamine Journal, 4 Dec 1908, p.3; newspapers.com image 1013081925; search-hit crop captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine read am-jj-obit-walker (controls passed): match is a spelling-champion entry, not a notice.")

add_src("media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg",
 image="media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg", thumb="mediacat/298_t.jpg", on_server=True,
 caption=("Jessamine County marriage register page (FamilySearch film 3:1:3QSQ-G9XF-JYWZ, image 99 of 316): the "
   "entry 'Wm Walker × Mary Murphy', ages 24 / 2[0?], date June [28] 1855 — THE IMAGE THAT CLOSED THE 1855 DEBT. "
   "Remaining columns (birthplace, residence, parents, officiant, bondsman) unresolvable at delivered zoom."),
 repository="FamilySearch film 3:1:3QSQ-G9XF-JYWZ (Jessamine Co. registers), image 99; viewer screenshot at 3x, 4 Sep 2026",
 citation="Jessamine Co. Ky. marriage register, FS film 3:1:3QSQ-G9XF-JYWZ img 99; entry Wm Walker x Mary Murphy; captured 4 Sep 2026.",
 transcription=None, attached_to=["IC417633DF0", "I0515A2BB4A"],
 verified_against_image="Controlled engine read am-1855-walker-murphy (controls passed): names + date + ages read; finer columns unresolved.")

add_src("media/299_1880_census_Brunton_NoahL_Louisa_James_Ada_Gilbert_Clay_DecaturIN.jpg",
 image="media/299_1880_census_Brunton_NoahL_Louisa_James_Ada_Gilbert_Clay_DecaturIN.jpg", thumb="mediacat/299_t.jpg", on_server=True,
 caption=("1880 U.S. census, Clay Township, Decatur County, Indiana, ED 56, sheet 324C, household 6130051 — "
   "Noah L. Brunton (52, head, b. Indiana), Louisa (44, wife, b. OHIO), James F. (21, son, farm laborer), "
   "Ada M. (14, daughter), Gilbert A. (12, son) — Gilbert in his childhood household; Noah's wife NAMED."),
 repository="NARA T9 via FamilySearch record 1:1:MHMG-FW3 (viewer screenshot at 4x, 4 Sep 2026)",
 citation="1880 U.S. Census, Clay Twp., Decatur, Indiana; ED 56, sh.324C; FS ark:/61903/1:1:MHMG-FW3; captured 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine read am-1880-brunton (controls passed): all five rows verified on the image.")

add_src("media/300_1910_census_SamWalker_LittleHickman_JessamineKY.jpg",
 image="media/300_1910_census_SamWalker_LittleHickman_JessamineKY.jpg", thumb="mediacat/300_t.jpg", on_server=True,
 caption=("1910 U.S. census, Little Hickman, Jessamine County, Kentucky, sheet 4A — Sam Walker (42, head), Bettie (38), "
   "Ella (16), Walter (15), Ellie (13), Clarrie (8), Louis (6), Ethel (2). Index adds: Sam's father b. TENNESSEE "
   "(image column unresolvable at delivered zoom)."),
 repository="NARA T624 via FamilySearch record 1:1:M2DF-R47 (viewer screenshot, 4 Sep 2026)",
 citation="1910 U.S. Census, Little Hickman, Jessamine, Kentucky; sh.4A; FS ark:/61903/1:1:M2DF-R47; captured 4 Sep 2026.",
 transcription=None, attached_to=["P0174"],
 verified_against_image="Controlled engine read am-1910-samwalker (controls passed): 8 members confirmed; father-birthplace column unresolved.")

add_src("media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg",
 image="media/301_Mechenried_marriages_1718-19_03159_04_0021.jpg", thumb="mediacat/301_t.jpg", on_server=True,
 caption=("Mechenried parish marriage register, Matricula 03159 frame 04_0021 (left page = one full year ending where "
   "the right page's 'Anno 1719' heading begins, i.e. 1718): the 10 October marriage of Joannes BREUNER (juvenis, "
   "p.t. pastoris in Burg[?]ach) filius Joannis Breuner et Barbarae, ex [?]inach, × Margaretha Bauerin, filia "
   "Georgii Bauer et Cunigundae p.m. ex Hop[f]a[r]th. BOTH parents' sets named (E0233, C047)."),
 repository="Diözesanarchiv Würzburg via Matricula Online, 03159 (Mechenried Ehen 1641-1746), frame 04_0021",
 citation="Pfarrmatrikel Mechenried 03159, Ehen, frame 04_0021 left page p.36, entry 10 Oct; read in controlled bands + decisive opus read 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine reads g12-03159_04_0021-L3 + decisive g12d-0421L3-breuner + g12d-0421-ptphrase (controls passed each).")

add_src("media/302_Mechenried_marriages_1725-26_03159_04_0027.jpg",
 image="media/302_Mechenried_marriages_1725-26_03159_04_0027.jpg", thumb="mediacat/302_t.jpg", on_server=True,
 caption=("Mechenried parish marriage register, Matricula 03159 frame 04_0027: the 30 Nov 1725 marriage (last entry "
   "of 1725, above the 1726 heading) of Joannes Brünnlein, filius Melchioris Brünnlein et Evae p.m. ex Beims[?], × "
   "Rosina Brücknerin, filia Melchioris Brückner et Katharinae. A DISTINCT Bru-family (Brünnlein ≠ Brünner) — closes "
   "the Joannes-candidate from this window."),
 repository="Diözesanarchiv Würzburg via Matricula Online, 03159, frame 04_0027",
 citation="Pfarrmatrikel Mechenried 03159, Ehen, frame 04_0027, entry 30 Nov 1725; decisive opus read g12d-0427L1L2 4 Sep 2026.",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine reads g12-03159_04_0027-L1 + decisive g12d-0427L1L2-joannes-full (controls passed).")

add_src("media/303_Mechenried_marriages_1720-21_03159_04_0022.jpg",
 image="media/303_Mechenried_marriages_1720-21_03159_04_0022.jpg", thumb="mediacat/303_t.jpg", on_server=True,
 caption=("Mechenried marriage register, 03159 frame 04_0022 (~1720-21): a Maius entry, groom Johannes Georgius, "
   "ludimagistri filius, surname UNRESOLVABLE at opus tier (first letter B or P; if B, possibly Bru-). Illegible is "
   "the finding (E0235 note)."),
 repository="Diözesanarchiv Würzburg via Matricula Online, 03159, frame 04_0022",
 citation="Pfarrmatrikel Mechenried 03159, Ehen, frame 04_0022; band read g12-03159_04_0022-L1 + decisive retry g12d-0422L1-brupass (unresolvable).",
 transcription=None, attached_to=[],
 verified_against_image="Controlled engine reads (controls passed): surname unresolvable at every magnification tried.")

add_src("media/304_Mechenried_marriages_1721-22_03159_04_0023.jpg",
 image="media/304_Mechenried_marriages_1721-22_03159_04_0023.jpg", thumb="mediacat/304_t.jpg", on_server=True,
 caption=("Mechenried marriage register, 03159 frame 04_0023 (~1721-22): 5 May 1721 Sebastianus Brüchner/Brückner × "
   "Barbara [R/W]ollingerin; and 29 Sept Henricus [G/B][al/ru]tner filius Jacobi × Margarita filia Balthasaris "
   "Dollneri/Zollneri — collateral Bru-adjacent entries from the sweep (tier SINGLE, band reads)."),
 repository="Diözesanarchiv Würzburg via Matricula Online, 03159, frame 04_0023",
 citation="Pfarrmatrikel Mechenried 03159, Ehen, frame 04_0023; band reads g12-03159_04_0023-L1/L3 (controls passed).",
 transcription=None, attached_to=[],
 verified_against_image="Controlled band reads (controls passed); no decisive opus re-read yet — attribute-grade only.")

add_src("ancestry:60901-harry-stephens-ss5",
 image_pending=True,
 caption="INDEX (image not in collection) · U.S., Social Security Applications and Claims Index, 1936-2007: Harry "
   "Stephens, b. 1 Apr 1871 New Albany, Indiana; father WILLIAM G STEPHENS; mother FELINDA JOHNSON; SSN 314-09-9655; "
   "May 1937 name listed as Harry Stephens. HIS OWN APPLICATION naming his parents.",
 repository="Ancestry collection 60901, record 9017388",
 citation="U.S., Social Security Applications and Claims Index, 1936-2007, Harry Stephens (SSN 314099655), Ancestry 60901:9017388, read 4 Sep 2026.",
 transcription=("Name: Harry Stephens | Birth: 1 Apr 1871, New Albany, Indiana | Father: William G Stephens | "
   "Mother: Felinda Johnson | SSN: 314099655 | Notes: May 1937: Name Listed As Harry Stephens"),
 attached_to=["I87BC081AB4"], verified_against_image=None)

add_src("ancestry:60716-harry-stephens-1957-death",
 image_pending=True,
 caption="INDEX (certificate image not pulled this session) · Indiana death certificate 1957: Harry Stephens, d. 14 "
   "Apr 1957 New Albany, Floyd Co., aged 86, married; b. 1 Apr 1871 New Albany; father WILLIAM Stephens; spouse Mrs. "
   "MARGARET Stephens. Year 1957 Roll 05.",
 repository="Ancestry collection 60716, record 3274414",
 citation="Indiana, U.S., Death Certificates 1899-2017, Harry Stephens d. 14 Apr 1957 New Albany; Ancestry 60716:3274414, read 4 Sep 2026.",
 transcription=("Name: Harry Stephens | Birth: 1 Apr 1871, New Albany, Indiana | Death: 14 Apr 1957, New Albany, Floyd, "
   "Indiana | Age 86 | Married | Father: William Stephens | Spouse: Mrs. Margaret Stephens | Registration 1957"),
 attached_to=["I87BC081AB4"], verified_against_image=None)

add_src("fs:obit-esther-salkeld-2021",
 image_pending=True,
 caption="OBITUARY TEXT (FS obit index, no image) · Esther L. Salkeld, b. 22 Oct 1932 New Albany, d. 5 Aug 2021 "
   "Clarksville Ind.; 'born ... to the late HARRY AND MARGARET STEPHENS'; survivors include siblings Walter 'Buddy' "
   "Stephens, Jerry Stephens and Nettie Luckett; predeceased by brothers Bill Stephens and Grant Stephens and sister "
   "Mary Brown. Published 13 Apr 2022 (New Albany, IN).",
 repository="FamilySearch, United States, Obituary Records 2014-2023, ark:/61903/1:1:XMJM-CT1P",
 citation="Esther L. Salkeld obituary, pub. 13 Apr 2022; FS ark:/61903/1:1:XMJM-CT1P (via 1:1:XMJM-CYM4), read in full 4 Sep 2026.",
 transcription=("Esther L. Salkeld October 22, 1932 - August 5, 2021 ... born October 22, 1932 in New Albany, Indiana "
   "to the late Harry and Margaret Stephens ... preceded in death by her husband Robert Salkeld; two brothers, Bill "
   "Stephens and Grant Stephens; and a sister, Mary Brown. Survived by ... siblings, Walter \"Buddy\" Stephens, Jerry "
   "Stephens and Nettie Luckett ..."),
 attached_to=["I87BC081AB4"], verified_against_image=None)

# close the 1855 debt: attach the image to the existing pending source
for s in S:
    if s["id"].startswith("fs:1804888"):
        s["image_pending"] = False
        s["image"] = "media/298_Jessamine_1855_marriage_register_WmWalker_MaryMurphy_FS_G9XF_img99.jpg"
        s["thumb"] = "mediacat/298_t.jpg"
        s["verified_against_image"] = ("Controlled engine read am-1855-walker-murphy (controls passed, 4 Sep 2026): "
            "entry reads 'Wm Walker × Mary Murphy, age 24 / age 2[0?], June [28] 1855'. Mary's second age digit and "
            "the remaining columns unresolved at delivered zoom — re-capture at higher zoom is the named route.")
        s["capture_attempted"] = (s.get("capture_attempted") or "") + (" | 4 SEP 2026 CLOSED: Ancestry 61372 browse has NO Jessamine "
            "county among its 106 options (N031); the FS film route delivered instead — img 99 captured at 3x zoom.")
        print("1855 debt closed:", s["id"])

json.dump(S, io.open(WS + r"\record\sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sources:", len(S))
