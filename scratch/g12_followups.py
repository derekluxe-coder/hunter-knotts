#!/usr/bin/env python3
"""g12_followups — decisive reads after the 60-band sweep (4 Sep session 2).

Queue (opus for German decisive, sonnet for American print/handwriting
verifications), 3 concurrent, each a separate engine `ask`:
  1. year heading + p.t. phrase, 03159 frame 04_0021 (the Breuner entry)
  2. full Joannes Brünnlein entry, frame 04_0027 (cross-band crop)
  3. the [Bru-/Pass-?] Maius entry, frame 04_0022
  4. 1900 census Stephens household rows (verify index against image)
  5. 1880 census Stephens parents household rows
  6. 1930 census Stephens second-family rows
  7. Jessamine Journal 4 Dec 1908 p3 Walker notice (screenshot)
  8. FS film G9XF img 99: 1855 Walker-Murphy register entry
  9. 1880 census Brunton household rows
 10. 1910 census Sam Walker household rows
"""
import concurrent.futures as cf
import os
import subprocess
import sys
import threading

WS = r"C:\Users\derek\hunter-knotts"
os.chdir(WS)
GEORGI = ("scratch/vision_test/engine/tg-idx-0004-right-bru__claude-opus__"
          "20260903_205425/c2.jpg")
LOCK = threading.Lock()

GERMAN_Q_YEAR = ("This is the TOP band of the LEFT page of one opening of the Mechenried "
  "marriage register. STATE THE YEAR HEADING: find the 'Anno 17..' heading at or near the "
  "top of the page (it may sit above the Januarius entries) and transcribe the year "
  "digit by digit. Then list the months that appear on this page in order. If the year "
  "digits will not resolve, say so letter group by letter group. Also transcribe any "
  "entry whose groom or bride surname begins B-r-u, letter by letter.")

GERMAN_Q_PT = ("DECISIVE LETTER-BY-LETTER READ of ONE phrase in a Mechenried marriage entry "
  "dated 10 Octobris on this crop. The groom line reads 'honestus Juvenis Joannes "
  "BREUNER p.t. [?] in [?]'. Transcribe the words after the groom's surname: (a) the "
  "abbreviation 'p.t.' and the noun that follows it (is it 'pastoris'? give every "
  "letter); (b) the place name after 'in' letter by letter (Burg...? Burgpreppach? "
  "something else?); (c) the groom's surname letter by letter — BREUNER or BRUNNER or "
  "BRÜNNER, state the vowels you see (e-u vs u-umlaut vs u-e); (d) the place after "
  "'ex [?]inach' at the end of the father clause. Mark unresolvable strokes [?]. Do "
  "not force a familiar word.")

JOANNES_Q = ("DECISIVE READ, full entry. This crop crosses a band boundary of the "
  "Mechenried marriage register (about 1726). It contains the WHOLE of a marriage entry "
  "dated 30 November (30 9bris): the groom is Joannes, son of Melchior and Eva, surname "
  "beginning B-r-u. Transcribe COMPLETELY letter by letter: (a) groom's forename and "
  "FULL SURNAME (Brünnlein? Brünner? state each letter); (b) the father's forename and "
  "surname; (c) the mother's name; (d) the BRIDE'S forename and surname; (e) bride's "
  "parents if named; (f) any place/occupation/dispensation words; (g) witnesses; (h) the "
  "year heading if visible. Mark unresolvable strokes [?]. Do not force a familiar name.")

BRUPASS_Q = ("DECISIVE READ. This band of the Mechenried marriage register (about 1720-21) "
  "contains a marriage entry under a MAIUS (May) heading whose groom is named Johannes "
  "Georgius, son of a ludimagister (schoolmaster), surname first letter ambiguous between "
  "B and P. Transcribe that entry COMPLETELY letter by letter: (a) groom's forenames; "
  "(b) groom's FULL SURNAME (state whether letters after the initial are r-u or other); "
  "(c) the father's name and title; (d) bride's forename and surname; (e) her parents if "
  "named; (f) the date; (g) witnesses. Mark unresolvable strokes [?]. Do not force a "
  "familiar name.")

CENSUS_Q_1900 = ("This is a native-resolution page of the 1900 U.S. census, New Albany, "
  "Floyd County, Indiana (Ward 6, West 10th Street). Find the household headed by Harry "
  "Stephens (roll 371, page 6, dwelling 116, family 123). Transcribe its rows exactly: "
  "each person's name, relationship, race, sex, birth month/year, age, marital status, "
  "years married, birthplace, parents' birthplaces, occupation. Expected from the index: "
  "Harry Stephens (head), Rebecca A (wife), May (daughter), Harry N (son). Report any "
  "DIFFERENCE from that expectation, and transcribe the father/mother birthplace columns "
  "for Harry carefully (England? Pennsylvania?). Mark illegible items [?].")

CENSUS_Q_1880 = ("This is a native-resolution page of the 1880 U.S. census, New Albany, "
  "Floyd County, Indiana (Lower Seventh Street, dwelling 91). Find the household headed "
  "by Wm. H. Stephen(s), a ~50-year-old born in England. Transcribe its rows exactly: "
  "each person's name, relationship, age, birthplace, parents' birthplaces, occupation. "
  "Expected from the index: Wm. H. Stephen (50, England), Filinda (47, Ohio), U. S. "
  "Grant Stephen (16), C. P. Morten Stephen (13), Bessie (10), Harry (8). Report any "
  "DIFFERENCE, and give the parents' names EXACTLY as the enumerator wrote them. Mark "
  "illegible items [?].")

CENSUS_Q_1930 = ("This is a native-resolution page of the 1930 U.S. census, New Albany, "
  "Floyd County, Indiana (West Seventh Street, ward 6, dwelling 381, family 422). Find "
  "the household headed by Harry Stephens (~58). Transcribe its rows exactly: each "
  "person's name, relationship, age, birthplace, parents' birthplaces, age at first "
  "marriage, occupation. Expected from the index: Harry Stephens (58, head), Anna (23, "
  "wife), Frank (13, son), Mary Lee (8, daughter), Wm E (2, son), Grant (0, son). Report "
  "any DIFFERENCE. Mark illegible items [?].")

OBIT_Q = ("This is a zoomed screenshot of page 3 of The Jessamine Journal (Nicholasville, "
  "Kentucky), Friday, December 4, 1908. A death notice concerning William W. Walker "
  "(died 23 Nov 1908) is on this page, near the highlighted search match. Find it and "
  "transcribe it COMPLETELY, word for word, including headline. Then state the column "
  "it sits in (left/center/right) and any other Walker items on the page. Mark "
  "illegible words [?].")

MARR1855_Q = ("This is a zoomed screenshot from FamilySearch film 3:1:3QSQ-G9XF-JYWZ "
  "(Jessamine County, Kentucky registers), image 99: a handwritten marriage register "
  "page from 1855. An entry for Wm Walker x Mary Murphy, married 28 June 1855, is on "
  "this page (the highlighted person). Transcribe the ENTIRE entry exactly: all "
  "columns (names, ages, birthplaces, residences, parents if given, date, by whom "
  "married, remarks/consent/bondsman if present). Also list the OTHER couples on the "
  "page briefly. Mark illegible words [?].")

CENSUS_Q_BRUNTON = ("This is a zoomed screenshot of the 1880 U.S. census, Clay Township, "
  "Decatur County, Indiana (ED 56, sheet 324C). Find the household headed by Noah L. "
  "Brunton (~52). Transcribe its rows exactly: names, relationships, ages, birthplaces "
  "(person + parents), occupations. Expected from the index: Noah L. Brunton (52, head), "
  "Louisa (44, wife, Ohio), James (21, son), Ada M. (14, daughter), Gilbert A. (12, "
  "son). Report any DIFFERENCE. Mark illegible items [?].")

CENSUS_Q_SAM = ("This is a zoomed screenshot of the 1910 U.S. census, Little Hickman, "
  "Jessamine County, Kentucky (sheet 4A). Find the household headed by Sam Walker (~42). "
  "Transcribe its rows exactly: names, relationships, ages, birthplaces, parents' "
  "birthplaces, occupations. Expected from the index: Sam Walker (42), Bettie (38, "
  "wife), Ella (16), Walter (15), Ellie (13), Clarrie (8), Louis (6), Ethel (2). "
  "Report any DIFFERENCE — especially the father's birthplace column for Sam "
  "(Tennessee?). Mark illegible items [?].")


def ask(tid, image, region, scale, question, reader):
    cmd = [sys.executable, "tools/reading_engine.py", "ask", "--id", tid,
           "--image", image, "--region", region, "--scale", str(scale),
           "--question", question,
           "--control", f"name=georgi;image={GEORGI};expect=Georgi",
           "--reader", reader]
    try:
        p = subprocess.run(cmd, cwd=WS, capture_output=True, text=True,
                           encoding="utf-8", timeout=1500)
        out = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        out = "DRIVER TIMEOUT"
    with LOCK:
        print(f"===== {tid}\n{out[-700:]}\n", flush=True)


NOT_HERE = (" If the described household is NOT inside this crop, answer exactly "
            "NOT HERE and nothing else.")

QUAD_Q = CENSUS_Q_1900 + NOT_HERE
QUAD_Q_1880 = CENSUS_Q_1880 + NOT_HERE
QUAD_Q_1930 = CENSUS_Q_1930 + NOT_HERE
JOBS = [
    ("g12y-0421-L-top",   "scratch/matricula/03159_04_0021.jpg", "0,0,1528,700",  1, GERMAN_Q_YEAR,  "claude-opus"),
    ("g12d-0421-ptphrase","scratch/matricula/03159_04_0021.jpg", "0,1702,1528,500", 2, GERMAN_Q_PT, "claude-opus"),
    ("g12d-0427L1L2-joannes-full", "scratch/matricula/03159_04_0027.jpg", "0,600,1528,800", 1, JOANNES_Q, "claude-opus"),
    ("g12d-0422L1-brupass","scratch/matricula/03159_04_0022.jpg", "0,0,1528,888",  1, BRUPASS_Q,    "claude-opus"),
    # 1900 census 3736x3672 -> quadrants 1868x1836 (3.4MP each)
    ("am-1900-q1", "scratch/stephens_1900_census.jpg", "0,0,1868,1836", 1, QUAD_Q, "claude-sonnet"),
    ("am-1900-q2", "scratch/stephens_1900_census.jpg", "1868,0,1868,1836", 1, QUAD_Q, "claude-sonnet"),
    ("am-1900-q3", "scratch/stephens_1900_census.jpg", "0,1836,1868,1836", 1, QUAD_Q, "claude-sonnet"),
    ("am-1900-q4", "scratch/stephens_1900_census.jpg", "1868,1836,1868,1836", 1, QUAD_Q, "claude-sonnet"),
    # 1880 census 3904x4608 -> sixths 1301x2304 (3.0MP each)
    *[f"am-1880-s{i}" for i in ()],  # placeholder removed below
    ("am-1930-t1", "scratch/stephens_1930_census.jpg", "0,0,1343,2860", 1, QUAD_Q_1930 + NOT_HERE, "claude-sonnet"),
    ("am-1930-t2", "scratch/stephens_1930_census.jpg", "1343,0,1342,2860", 1, QUAD_Q_1930 + NOT_HERE, "claude-sonnet"),
    ("am-1930-t3", "scratch/stephens_1930_census.jpg", "2685,0,1343,2860", 1, QUAD_Q_1930 + NOT_HERE, "claude-sonnet"),
    ("am-jj-obit-walker", "scratch/browser_shots/jj_walker_notice_max.png", None, 1, OBIT_Q, "claude-sonnet"),
    ("am-1855-walker-murphy", "scratch/browser_shots/fs_img99_3x.png", None, 1, MARR1855_Q, "claude-sonnet"),
    ("am-1880-brunton",   "scratch/browser_shots/fs_1880_brunton_household_4x_doc.png", None, 1, CENSUS_Q_BRUNTON, "claude-sonnet"),
    ("am-1910-samwalker", "scratch/browser_shots/fs_1910_samwalker_household.png", None, 1, CENSUS_Q_SAM, "claude-sonnet"),
]
# 1880 sixths appended programmatically
for i in range(6):
    JOBS.insert(8 + i, (f"am-1880-s{i+1}", "scratch/stephens_1880_census.jpg",
                        f"{i*1301},0,1301,2304", 1, QUAD_Q_1880, "claude-sonnet"))

if __name__ == "__main__":
    only = sys.argv[1:] or None
    jobs = [j for j in JOBS if not only or j[0] in only]
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(ask, *j) for j in jobs]
        for f in cf.as_completed(futs):
            f.result()
    print("ALL FOLLOW-UP READS DONE", flush=True)
