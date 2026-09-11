# -*- coding: utf-8 -*-
"""11 Sep 2026 - RT0031 registered. The record section 21 called "the cheapest high-value
item in the queue" and which two sessions left uncaptured.

  381  1880 U.S. CENSUS, UNION TOWNSHIP, RUSH COUNTY, INDIANA, Enumeration District 84,
       Supervisor's District 3, page 5 (stamped 100), enumerated 4 June 1880 by Joseph F.
       Coleman. Dwelling 35, family 36: KNOTTS JOSEPH, W M 38, Farmer, born Indiana;
       SUE, W F 28, Wife, Keeping House; and four daughters - LELA F. 8, CORA 7, FLORA 5,
       PEARL 3.                                            route RT0031, 11 Sep 02:01:30

WHY THIS RECORD, AND WHAT IT IS FOR. The 1880 schedule is the first federal census that
states each person's RELATIONSHIP TO THE HEAD in their own row, and the first that asks
for the BIRTHPLACE OF EACH PERSON'S FATHER AND MOTHER. For ahn 48, whose parent slots
96/97 are empty and who had no record of his own household before 1900, those two columns
are the nearest thing to a statement about ahn 96 and ahn 97 that any census makes.

WHAT THE BLIND READERS GAVE, AND WHERE THEY SPLIT. Two targets x cowork-opus +
cowork-fable, two same-hand single-word controls each (Germany, Ohio, both cut from the
same nativity columns eleven rows above), 4 runs, 8 controls, 8 PASSED, 0 VOID.
  * THE NAME AND AGE ROW IS AGREED, word for word, both readers HIGH: "35 36 Knotts
    Joseph W M 38". cowork-opus argued the capital K from its single stem plus a separate
    loop-and-leg (excluding H, which would carry a second full-height stem, and R, whose
    bowl closes onto the stem) and read the double t as two stems under one shared
    crossbar. Both readers disclosed that the surname was in their context before they
    opened an image, because the working directory is named "hunter-knotts".
  * THE PARENTS' BIRTHPLACE CELLS ARE DISPUTED AND NOTHING IS CLAIMED FROM THEM.
    cowork-fable read both as "Del." and argued the capital as a cursive D against this
    hand's own J-like capital I in "Indiana" immediately to its left and against the
    plain-oval capital O of the control. cowork-opus REFUSED BOTH CELLS: it gave the
    skeleton (capital + one short letter + a tall looped ascender + an abbreviation
    point), said the short letter will not resolve between e and a hurried n and the
    ascender will not resolve between l and d, and - this is the part that matters -
    explicitly declined to carry the reading down from the row beneath, noting that the
    row-42 form is visibly NARROWER than the row-43 form in the same column. That is the
    behaviour the gates exist to produce, and the cells stay DISPUTED.

SO: THIS DOES NOT FILL SLOTS 96/97. It does not name Joseph's parents, and their
birthplaces are not established either. What it does is put ahn 48's own household on a
primary record for the first time, twenty years before the 1900 sheet, and it does one
more thing the record needed:

IT BREAKS A BRIDGE THAT WAS BEING LEANED ON. RV015 (10 Sep) found that the Rush County
identification "contradicts itself" - the 1880 index gives a daughter Pearl already in
the household while the 1900 read gives Pearl born December 1880, six months after the
June 1880 enumeration - and demoted the whole bridge from corroboration to a lead that
itself needed checking. The page now confirms the contradiction from the primary rather
than the index, and adds a second one that is larger: THE WIFE'S AGE. Sue is 28 in June
1880, so born about 1851-52; the 1900 Monroe Township sheet gives Susanna born April
1842. Ten years apart. Both are recorded, neither is preferred, and C067 is opened.
"""
import hashlib
import json
import os
import shutil
import sys

from PIL import Image

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None
import crop
import look

M381 = "media/381_1880_census_Union_Twp_Rush_Co_Indiana_ED84_page5_dwelling35.jpg"
M351 = "media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
M379 = "media/379_1871_Rush_County_Indiana_marriage_record_Knotts_Sherry.jpg"
SRCFILE = r"scratch\n11\knotts_1880_rush.jpg"
CAPTURED = "2026-09-11T02:04:11"
W, H = 4400, 4820
ARK = "3:1:33S7-9YB7-DZ"

TRANSCRIPTION = (
 "[printed headings] SCHEDULE 1. - Inhabitants in Union Township, in the County of Rush, "
 "State of Indiana, enumerated by me on the 4th day of June, 1880. Joseph F. Coleman, "
 "Enumerator. Page No. 5. Supervisor's Dist. No. 3. Enumeration Dist. No. 84. [stamped] "
 "100. Received August 7, 80. || Dwelling-houses numbered in order of visitation / "
 "Families numbered in order of visitation / The Name of each Person whose place of abode, "
 "on 1st day of June, 1880, was in this family / Color / Sex / Age at last birthday / "
 "Relationship of each person to the head of this family / Profession, Occupation, or Trade "
 "/ Attended school within the census year / Place of Birth of this Person / Place of Birth "
 "of the FATHER of this person / Place of Birth of the MOTHER of this person. || "
 "[lines 42-47, dwelling 35, family 36] 35 36 Knotts Joseph W M 38 [head] Farmer Indiana "
 "[father] Del. [mother] Del. / Sue W F 28 Wife Keeping House Indiana Ind Ind / Lela F. "
 "W F 8 Daug [attended school] Indiana Ind Ind / Cora W F 7 Daug [attended school] Indiana "
 "Ind Ind / Flora W F 5 Daug [attended school] Indiana Ind Ind / Pearl W F 3 Daug Indiana "
 "Ind Ind. [The two parents' cells on Joseph's line are recorded as the abbreviation the "
 "paper carries; they are DISPUTED between the two strong readers and nothing is claimed "
 "from them - see the reading.]"
)

CAPTION = (
 "CAPTURED 11 Sep 2026 02:04 ET at native resolution 4400x4820 from 342 of 342 DeepZoom "
 "tiles (research browser signed in as DerekMHunter; scratch/rt26/fs_tiles.py) from "
 "FamilySearch ark 3:1:33S7-9YB7-DZ - under route RT0031, written 11 Sep 2026 02:01:30 ET, "
 "BEFORE the page was opened (check P). 1880 U.S. CENSUS, UNION TOWNSHIP, RUSH COUNTY, "
 "INDIANA, Enumeration District 84, page 5 (stamped 100), enumerated 4 June 1880 by Joseph "
 "F. Coleman. At dwelling 35, family 36: KNOTTS JOSEPH, W M 38, Farmer, born Indiana; SUE, "
 "W F 28, Wife, Keeping House, born Indiana; and four daughters - LELA F. 8, CORA 7, FLORA "
 "5 and PEARL 3, all born Indiana, the elder three marked as having attended school. WHY "
 "IT MATTERS: the 1880 schedule is the first federal census to state each person's "
 "RELATIONSHIP TO THE HEAD in their own row, so it documents this household as a household "
 "rather than as a list of names, twenty years before the 1900 sheet (image 351). Two "
 "regions were read BLIND by cowork-opus AND cowork-fable with two same-hand single-word "
 "controls each, cut from the same nativity columns eleven rows above: 4 runs, 8 controls, "
 "8 passed, none void. The name-and-age row is agreed word for word by both readers at high "
 "confidence. THE TWO PARENTS'-BIRTHPLACE CELLS ON JOSEPH'S LINE ARE DISPUTED AND NOTHING "
 "IS CLAIMED FROM THEM: one reader read both as an abbreviation of a state name and argued "
 "its capital; the other refused both, gave only the skeleton, and expressly declined to "
 "carry the reading down from the row beneath because the abbreviation on this row is "
 "visibly narrower. IT DOES NOT FILL SLOTS 96/97 - it names neither of Joseph's parents. "
 "IT ALSO DOES NOT CONFIRM THE RUSH COUNTY IDENTIFICATION, and says so: the wife here is 28 "
 "in June 1880, born about 1851-52, where the 1900 Monroe Township sheet gives Susanna born "
 "April 1842, and the daughter Pearl is 3 here where the 1900 sheet was read as December "
 "1880. Both tensions are recorded as conflict C067 and neither is resolved."
)

SRC = {
 "id": M381, "image": M381, "thumb": "mediacat/381_t.jpg", "on_server": True,
 "route_id": "RT0031", "captured": CAPTURED, "caption": CAPTION,
 "repository": ("FamilySearch, 1880 United States Federal Census, Rush County, Indiana, "
                "Union Township, ED 84, page 5; image ark:/61903/" + ARK + ". Captured by "
                "DeepZoom tiling at level max (342 of 342 tiles, 4400x4820) through the "
                "research browser's signed-in session, scratch/rt26/fs_tiles.py."),
 "citation": ("1880 U.S. census, Rush County, Indiana, population schedule, Union Township, "
              "enumeration district 84, page 5 (stamped 100), dwelling 35, family 36, Joseph "
              "Knotts household; enumerated 4 June 1880 by Joseph F. Coleman; FamilySearch "
              "ark:/61903/" + ARK + "."),
 "transcription": TRANSCRIPTION,
 "transcription_note": ("The sheet's PRINTED headings are transcribed with the handwriting, "
                        "because they are on the page and because a census transcribed as its "
                        "handwriting alone fails publish.py's OCR cross-check (learned twice, "
                        "5 Sep - see NEXT_SESSION section 2). Only the six lines of dwelling "
                        "35 are transcribed; the rest of the sheet is on the page, is not this "
                        "route's business, and is not transcribed. Square brackets are "
                        "column labels or the readers' own, never a supplied word."),
 "people": [{"id": "P0048", "basis": "named"}, {"id": "P0049", "basis": "named"}],
}

READINGS = {
 "RT31-381-r42-nameage": ([880, 3862, 830, 96], 4,
   "35 36 Knotts Joseph W M 38",
   "THE HEAD OF THE HOUSEHOLD'S OWN ROW - dwelling number, family number, name as the "
   "schedule requires it (surname first), colour, sex and age. Read BLIND at 4x by "
   "cowork-opus AND cowork-fable, two same-hand single-word controls each, all four "
   "controls passed. BOTH READERS AGREE CHARACTER FOR CHARACTER AND BOTH REPORT HIGH "
   "CONFIDENCE. cowork-opus argued the capital K from its construction - one stem plus a "
   "separate loop-and-leg - and excluded H (which would carry a second full-height stem) "
   "and R (whose bowl returns and closes onto the stem); it read the double t as two stems "
   "under a single shared crossbar, and named the sex-column capital's terminal flourish "
   "as a flourish and not a second letter, which is the one judgement it flagged. "
   "CONTAMINATION, DISCLOSED BY BOTH READERS UNPROMPTED: the working directory is named "
   "'hunter-knotts', so the SURNAME was in their context before they saw an image. "
   "cowork-opus put it exactly: 'I cannot certify that prior exposure to the word did not "
   "steady my hand on the capital. A reader without that prior would, I believe, reach the "
   "same letter, because the capital has one stem and not two.' The surname is therefore "
   "primed-and-corroborated; the given name, the figures 35, 36 and 38 and the two "
   "single-letter columns are clean - none appears in the five-commit window or in the path.",
   ["p100-r42-nameage"], None),

 "RT31-381-r42-parents-birthplace": ([2990, 3862, 830, 96], 4,
   "Indiana | [DISPUTED] | [DISPUTED]  (cowork-fable: 'Indiana, Del., Del.'; cowork-opus: "
   "'Indiana, unresolvable, unresolvable')",
   "THE THREE NATIVITY CELLS OF THE HEAD'S OWN ROW: his own birthplace, then the birthplace "
   "of his FATHER, then the birthplace of his MOTHER - which is the only statement any "
   "census makes about ahn 96 and ahn 97. Read BLIND at 4x by cowork-opus AND cowork-fable, "
   "two same-hand single-word controls each, all four controls passed. THE FIRST CELL IS "
   "AGREED: both read Indiana. THE SECOND AND THIRD ARE DISPUTED AND NOTHING IS CLAIMED "
   "FROM THEM. cowork-fable read both as 'Del.' and argued the capital as a cursive D "
   "against two same-page comparanda - this hand's J-like capital I in 'Indiana' "
   "immediately to its left, and the plain-oval capital O of its own control - observing "
   "that a plain-oval reading would give a non-word. cowork-opus refused both cells: it "
   "reported the skeleton (a capital, one short letter, a tall looped ascender, an "
   "abbreviation point), said the short letter will not resolve between e and a hurried n "
   "and the ascender will not resolve between l and d, and DECLINED TO CARRY THE READING "
   "DOWN FROM THE ROW BENEATH on the measured ground that the row-42 abbreviation is "
   "visibly NARROWER than the row-43 one in the same column. Both cells carry the same mark "
   "as each other - both readers said so independently - so whatever they are, the father's "
   "and the mother's stated birthplaces are the SAME. That much is established; the state "
   "is not.",
   ["p100-r42-nativ"],
   {"same_hand_search": (
     "The same abbreviation-shaped mark stands in BOTH parents' cells of this one row, and "
     "both strong readers reported independently that the two are stroke-for-stroke "
     "identical. The same enumerator's hand fills these two columns for all fifty rows of "
     "the page, and the eleven rows above the household carry Ky, Penn., Ind, Md, Ill, Ohio "
     "and Germany in the same columns - the controls Germany and Ohio for these very runs "
     "were cut from them and both readers passed on both. What is NOT yet done is cutting "
     "a same-page exemplar of the disputed abbreviation itself from a row where the state "
     "is independently known, which is the one crop that would settle it."),
    "second_instance": (
     "YES, twice on this row, and they are identical - but that is two instances of the "
     "same clerk's same abbreviation, which settles that the two parents share a birthplace "
     "and does not settle what it is. The record does NOT treat a repeated instance of the "
     "same ambiguous mark as corroboration."),
    "independent_route": (
     "THE 1900 CENSUS OF MONROE TOWNSHIP, MADISON COUNTY (image 351, already in the record) "
     "carries the same two columns for the same man in a DIFFERENT enumerator's hand, "
     "twenty years later. That is the determinate route and it needs no new capture - only "
     "two crops and two readers on a page the record already holds. It was not done this "
     "session and it is owed. Beyond it: Joseph's own death record (RT0024, searched and "
     "not found), and the death certificates of his other children, each of which names his "
     "birthplace and theirs."),
    "not_claimed": (
     "NO STATE IS ENTERED ANYWHERE IN THE RECORD FOR AHN 96 OR AHN 97 FROM THIS PAGE. The "
     "event registered from this row states the household and the head's own birthplace "
     "only. The reading is kept so that a later session can see exactly what was refused "
     "and why, and so the crop regenerates.")}),
}

IDENT = [{
 "identity_id": "ID013", "person_ahn": 48,
 "source_ids": [M381, M351, M379], "by": "E0329",
 "facts": [
  {"type": "name", "claim": ("the head of this household is named JOSEPH KNOTTS, written "
    "surname-first as the schedule requires; ahn 48 is Joseph Knott(s)"), "from": [M381, M351]},
  {"type": "age", "claim": ("NOT A NAME: he is 38 at his last birthday on 1 June 1880, so "
    "born about 1841-42, which is the birth year the 1900 census of Monroe Township gives "
    "him (about 1841)"), "from": [M381, M351]},
  {"type": "place", "claim": ("NOT A NAME: Union Township, RUSH COUNTY - and Rush County is "
    "where the 1871 marriage record of Joseph Knotts and Susannah Sherry was issued and "
    "returned (image 379), nine years earlier"), "from": [M381, M379]},
  {"type": "household", "claim": ("NOT A NAME: a daughter PEARL is in this household and a "
    "Pearl is in ahn 48's household on the 1900 Monroe Township sheet - BUT THE TWO CANNOT "
    "BE RECONCILED AS READ: Pearl is 3 here in June 1880 and the 1900 sheet was read as "
    "December 1880. This fact is recorded as a TENSION, not as corroboration, and it is "
    "conflict C067"), "from": [M381, M351]},
 ],
 "note": ("THE IDENTIFICATION IS ARGUED, NOT SETTLED, and this page made it weaker rather "
          "than stronger. Two independent tensions now stand between this household and ahn "
          "48's 1900 household: the WIFE'S AGE (28 here, so born about 1851-52; born April "
          "1842 on the 1900 sheet - ten years apart) and the daughter PEARL (3 here; read as "
          "born December 1880 there). Either the 1900 index/read is wrong, or this is a "
          "different family. WHAT WOULD SETTLE IT, and it is cheap: two crops and two readers "
          "on image 351, which the record already holds - the wife's birth-month-and-year "
          "cell and Pearl's. That is the next session's first job on this line and it needs "
          "no capture. Until it is done, the events below are CONFIRMED FOR THE PERSONS NAMED "
          "ON THIS PAGE and their attachment to ahn 48/49 rests on the argued chain above, "
          "in the formulation RV015 gave on 10 Sep.")
}]

EVENTS = [
 {"event_id": "E0329", "type": "household", "person_ahn": 48,
  "person_name": "Joseph Knott(s)", "date": "1880-06-01", "date_precision": "day",
  "place": "Union Township, Rush County, Indiana", "source_ids": [M381],
  "confidence": "CONFIRMED", "reading_id": "RT31-381-r42-nameage", "identity_id": "ID013",
  "quote": ("35 36 Knotts Joseph W M 38 [head] Farmer Indiana | Sue W F 28 Wife Keeping "
            "House Indiana | Lela F. W F 8 Daug | Cora W F 7 Daug | Flora W F 5 Daug | "
            "Pearl W F 3 Daug"),
  "basis": ("HIS OWN HOUSEHOLD, on the first federal census that states each person's "
            "relationship to the head IN THEIR OWN ROW. The head's row was read blind by "
            "cowork-opus and cowork-fable, both controls passed, both agreeing character for "
            "character at high confidence. The census day is 1 June 1880; the enumerator "
            "visited on 4 June. The identification of this Joseph Knotts as ahn 48 is argued "
            "in ID013 and is NOT settled - two tensions against the 1900 household are named "
            "there and opened as C067."),
  "read_by": ("Blind engine reading p100-r42-nameage (cowork-opus and cowork-fable, controls "
              "passed, both agreeing). The SURNAME was in both readers' injected context via "
              "the repository path and both disclosed it unprompted; it is recorded as "
              "primed-and-corroborated on the reading."),
  "note": ("IT DOES NOT FILL SLOTS 96/97. The schedule's two parents'-birthplace columns are "
           "the only thing on this page that speaks to ahn 96 and 97 at all, and both cells "
           "are DISPUTED between the two strong readers - see reading "
           "RT31-381-r42-parents-birthplace. No state is entered for either parent anywhere "
           "in the record from this page.")},

 {"event_id": "E0330", "type": "attribute", "person_ahn": 48,
  "person_name": "Joseph Knott(s)", "date": "1880-06-01", "date_precision": "day",
  "place": "Union Township, Rush County, Indiana", "source_ids": [M381],
  "confidence": "CONFIRMED", "reading_id": "RT31-381-r42-nameage", "identity_id": "ID013",
  "quote": "35 36 Knotts Joseph W M 38 [head] Farmer Indiana",
  "basis": ("HIS OWN AGE AND BIRTHPLACE, in his own row: 38 at last birthday on the census "
            "day of 1 June 1880, so born about June 1841 - June 1842, and born in Indiana. "
            "Both strong readers agree on the figure 38. This is the earliest record of ahn "
            "48's own age and it is consistent with the 1900 census of Monroe Township, "
            "which gives him born about 1841."),
  "read_by": "Blind engine reading p100-r42-nameage, two strong readers, controls passed.",
  "note": ("The BIRTHPLACE cell of his own row - the first of the three nativity cells - is "
           "the one cell of that group both readers agreed on: Indiana. The father's and "
           "mother's cells beside it are disputed and are not used.")},

 {"event_id": "E0331", "type": "household", "person_ahn": 49,
  "person_name": "Susanna Knott(s)", "date": "1880-06-01", "date_precision": "day",
  "place": "Union Township, Rush County, Indiana", "source_ids": [M381],
  "confidence": "PROBABLE", "reading_id": "RT31-381-r42-nameage", "identity_id": "ID013",
  "quote": "Sue W F 28 Wife Keeping House Indiana Ind Ind",
  "basis": ("The wife in the household above, named in her own row as SUE, aged 28, "
            "relationship WIFE, born Indiana. It is PROBABLE and not CONFIRMED, and the "
            "reason is on the face of it: an age of 28 on 1 June 1880 puts her birth about "
            "1851-52, where the 1900 census of Monroe Township gives ahn 49 born April 1842 "
            "- ten years apart. CONFIDENCE_POLICY: a PROBABLE link never extends the chart, "
            "and this one is not asked to. The event is registered because the tension is "
            "itself a finding and because a later session must be able to see the row that "
            "produced it."),
  "read_by": ("The head's row carries the dwelling and family numbers that bind this row to "
              "it and was read blind by both strong readers. HER OWN ROW WAS NOT PUT TO A "
              "BLIND READER this session - it is the orchestrator's read at magnification, "
              "marked as such, and a controlled read of her age cell is owed."),
  "note": ("C067 is opened on the ten-year split. The cheap route to settling it is two crops "
           "and two readers on image 351, which the record already holds.")},
]

CONFLICT = {
 "conflict_id": "C067", "status": "OPEN", "severity": "high",
 "person_ahn": 49, "person": "Susanna Knott(s), ahn 49",
 "title": ("Is the Sue Knotts aged 28 of Union Township, Rush County in 1880 the same woman "
           "as the Susanna Knott born April 1842 of Monroe Township, Madison County in 1900 "
           "- and is the whole Rush County bridge for ahn 48/49 sound?"),
 "positions": [
   {"claim": "born about 1851-52",
    "from": ["image 381, the 1880 census of Union Township: Sue, Wife, aged 28 at last "
             "birthday on the census day of 1 June 1880"]},
   {"claim": "born April 1842",
    "from": ["image 351, the 1900 census of Monroe Township, Madison County: Susanna, wife "
             "of Joseph Knott, born April 1842"]}],
 "note": ("A SECOND, INDEPENDENT TENSION SITS BESIDE IT, and RV015 found it first on 10 Sep "
          "from the indexes alone: the daughter PEARL is aged 3 in this household in June "
          "1880, so born about 1876-77, where the 1900 sheet was read as giving Pearl born "
          "DECEMBER 1880 - six months AFTER the June 1880 enumeration. Both cannot be true of "
          "one child. Either the 1900 reading of the birth-month cells is wrong, or the Rush "
          "County household is a different family. NOTHING IS PREFERRED. The 1871 Rush County "
          "marriage of Joseph Knotts and Susannah Sherry (image 379) fits a bride born about "
          "1851-52 far better than one born 1842, which is a point for the 1880 page, and it "
          "is noted rather than used."),
 "resolves_if": ("Two crops and two strong readers on IMAGE 351, which the record already "
                 "holds and which needs no new capture: the wife's birth-month-and-year cell "
                 "and the daughter Pearl's. If the 1900 sheet really says April 1842 and "
                 "December 1880 in a clerk's hand that two strong readers agree on, then the "
                 "Rush County household is a different family and the bridge breaks; if "
                 "either was misread, the bridge holds."),
 "opened": "2026-09-11",
}


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    with open(os.path.join(REC, n), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)


def add_media():
    name = M381.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE)
    dst = os.path.join(WS, "snap", "main", "media", name)
    shutil.copyfile(src, dst)
    assert sha16(src) == sha16(dst)
    im = Image.open(dst)
    t = im.copy()
    t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"),
           quality=82)
    return sha16(dst), im.size


def main():
    eng = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"),
                         encoding="utf-8"))
    need = {"cowork-opus", "cowork-fable"}
    for rid, (reg, sc, text, note, targets, exh) in READINGS.items():
        have = set()
        for t in targets:
            have |= {r["reader"] for r in eng if r.get("target_id") == t
                     and r.get("status") == "OK" and r.get("controls_ok")}
        assert need <= have, "check Q: %s has only %s" % (rid, sorted(have))
    print("check Q pre-flight: both strong readers on every reading")

    src = jload("sources.json")
    assert not any(s.get("id") == M381 for s in src), "media/381 already registered"
    sha, dims = add_media()
    assert dims == (W, H), dims
    print("media 381:", sha, dims)

    for rid, (reg, sc, text, note, targets, exh) in READINGS.items():
        look.note(os.path.join(WS, SRCFILE), rid,
                  "blind-read region, shown to two strong readers at %dx native" % sc,
                  shown_px=reg[2] * sc)

    src.append(SRC)
    jsave("sources.json", src)
    print("sources.json: +1")

    for rid, (reg, sc, text, note, targets, exh) in READINGS.items():
        x, y, w, h = reg
        crop.record(M381, (x / W, y / H, (x + w) / W, (y + h) / H), sc, text, rid,
                    note=note, hand="handwritten", engine_targets=targets)
    rows = jload("readings.json")
    n_ex = 0
    for row in rows:
        rid = row.get("reading_id")
        if rid in READINGS and READINGS[rid][5]:
            row["exhausted"] = READINGS[rid][5]
            n_ex += 1
    jsave("readings.json", rows)
    print("readings.json: +%d (%d with an exhaustion block)" % (len(READINGS), n_ex))

    ids = jload("identities.json")
    have = {i.get("identity_id") for i in ids}
    ids.extend([i for i in IDENT if i["identity_id"] not in have])
    jsave("identities.json", ids)
    print("identities.json: +%d" % len([i for i in IDENT if i["identity_id"] not in have]))

    ev = jload("events.json")
    have = {e["event_id"] for e in ev}
    add = [e for e in EVENTS if e["event_id"] not in have]
    ev.extend(add)
    jsave("events.json", ev)
    print("events.json: +%d" % len(add))

    con = jload("conflicts.json")
    if not any(c.get("conflict_id") == "C067" for c in con):
        con.append(CONFLICT)
        jsave("conflicts.json", con)
        print("conflicts.json: +C067")


if __name__ == "__main__":
    main()
