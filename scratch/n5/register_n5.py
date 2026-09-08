# -*- coding: utf-8 -*-
"""8 Sep 2026 night run, batch N5.

  362  1950 U.S. census, Monroe Twp, Madison Co., Ind., E.D. 48-84, sheet 32, lines 10-11:
       the Duane C. Knotts household - ahn 6 and ahn 7          route RT0011 (banked 7 Sep)
  363  1950 U.S. census, Alexandria, Madison Co., Ind., E.D. 48-77, sheet 22, lines 20-24:
       the Frederick E. Kilgore household - ahn 14 and ahn 15   route RT0012 (banked 7 Sep)
  364  Will of Samuel Hunter Senr, Jessamine Co., Ky., Will Book G p. 526, 29 Nov 1848
                                                                route RT0002 (standing dig)

WHY IT MATTERS: ahn 6 (Cecil Duane Knotts) and ahn 7 (Carolyn Sue Kilgore) carried NO document
of any kind - both their events (E0140, E0157) cite prose:card-narrative. They now have a
federal census. 364 is the first product of the Thomas Hunter standing dig (RT0002) to reach
the record.

READINGS (check Q - two strong readers, controls passed, per registered quote):
  kn1950-mon-l10    AGREED   'Knotts, Duane C.' / 'Head' / 294 / 83 / Yes
  kn1950-mon-l11    AGREED   ditto surname / 'Carolyn S' / 'wife'
  kn1950-alx-l20    AGREED   'Kilgore, Frederick E.' / 'Head' / 720 W. Adams / 187-
  kn1950-alx-l2124  AGREED   rows 19-26 in full, both readers CONFIDENCE high
  sh1848-will-testator   DISPUTED final letter (opus Hunter / fable Hunten), both passed
  sh1848-will-daughters  AGREED but for Nancy's surname (fable Gibony / opus Gib+vowel+nasal)
  sh1848-will-relword    DISPUTED (opus 'Law' / fable 'saw'); BOTH EXCLUDE 'son'
  sh1848-will-son, sh1848-will-date  ONE strong reader only (opus VOID on a control) - NOT
       registered as readings; they owe an opus re-ask.
Fields with no blind read (ages, race, marital status, birthplace columns; the will's
middle paragraph) are named as the orchestrator's own magnified read and are NOT quoted
as engine readings.
"""
import json, os, sys, hashlib, shutil
from PIL import Image
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
REC = os.path.join(WS, "record")
Image.MAX_IMAGE_PIXELS = None

M362 = "media/362_1950_census_Monroe_Twp_Madison_IN_ED48-84_sheet32_Knotts_household.jpg"
M363 = "media/363_1950_census_Alexandria_Madison_IN_ED48-77_sheet22_Kilgore_household.jpg"
M364 = "media/364_1848_will_Samuel_Hunter_Senr_Jessamine_KY_Will_Book_G_p526.jpg"
SRCFILE = {M362: r"scratch\n4\n1950_monroe_ed4884_s32.jpg",
           M363: r"scratch\n4\n1950_alexandria_ed4877_s22.jpg",
           M364: r"scratch\jess_pr_FG_img644.jpg"}
CAPTURED = {M362: "2026-09-07T05:34:19", M363: "2026-09-07T05:34:19", M364: "2026-09-06T02:38:00"}
ROUTE = {M362: "RT0011", M363: "RT0012", M364: "RT0002"}

def add_media(mid):
    name = mid.split("/", 1)[1]
    src = os.path.join(WS, SRCFILE[mid])
    dst = os.path.join(WS, "snap", "main", "media", name)
    assert os.path.exists(src), src
    shutil.copyfile(src, dst)
    im = Image.open(dst); w, h = im.size
    t = im.copy(); t.thumbnail((400, 400))
    t.save(os.path.join(WS, "snap", "main", "mediacat", name.split("_")[0] + "_t.jpg"), quality=82)
    return hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16], (w, h)

def main():
    idmap = json.load(open(os.path.join(REC, "idmap.json"), encoding="utf-8"))
    P = {a: idmap["by_ahn"][str(a)] for a in (6, 7, 14, 15, 64)}
    print("ids:", P)
    src = json.load(open(os.path.join(REC, "sources.json"), encoding="utf-8"))
    for m in (M362, M363, M364):
        assert not any(s.get("id") == m for s in src), m
    sha, dims = {}, {}
    for m in (M362, M363, M364):
        sha[m], dims[m] = add_media(m); print("media", m[:46], sha[m], dims[m])

    CAP1950 = ("CAPTURED 7 Sep 2026 05:34:19 ET from the NARA 1950 census IIIF service (free, no login) "
               "under route RT0011/RT0012, written 05:33:37 ET - before the capture (check P). Banked "
               "unregistered through two runs because the enumerator's hand owed two strong readers.")

    src.append({
        "id": M362, "image": M362, "thumb": "mediacat/362_t.jpg", "on_server": True,
        "caption": (CAP1950 + " 1950 UNITED STATES CENSUS, Indiana, Madison County, Monroe Township, "
            "Enumeration District 48-84, sheet 32, lines 10 and 11. Line 10: serial 294, agriculture "
            "questionnaire 83, 'Knotts, Duane C.', HEAD. Line 11: the surname repeated as a ditto rule, "
            "'Carolyn S', WIFE. This is the FIRST DOCUMENT OF ANY KIND for ahn 6 CECIL DUANE KNOTTS and "
            "ahn 7 CAROLYN SUE KILGORE, whose only events until now (E0140, E0157) cited the family card "
            "narrative and no record. The names, the relationship words and the household numbers were "
            "read blind by cowork-opus and cowork-fable with padded controls; both readers passed all four "
            "controls and agreed. NOT blind-read and therefore not quoted as engine readings: the age, "
            "race, marital-status and birthplace columns, which fall outside the read crop - those are the "
            "orchestrator's own magnified read (both aged in their teens, both born Indiana, both married)."),
        "repository": "National Archives and Records Administration, 1950census.archives.gov (free public IIIF); captured 7 Sep 2026 under RT0011",
        "citation": ("1950 U.S. census, Madison County, Indiana, population schedule, Monroe Township, "
            "enumeration district 48-84, sheet 32, lines 10-11, Duane C. Knotts household; NARA, "
            "1950census.archives.gov; captured 7 Sep 2026 after the route line was written."),
        "transcription": ("Line 10: [brace] | 294 | Yes | 83 | Knotts, Duane C. | Head    "
            "Line 11: [ditto rule], Carolyn S | wife    "
            "(Marginal note beside line 10 read as '3.6 mi / on left' by one reader and '3 1/2 mi / on "
            "le[y/f]t' by the other - carried disputed. A heavy ink blob sits over the last letter of "
            "'Duane'; both readers judged it too large to be an i-dot. The middle initial after Carolyn "
            "is over-inked: both readers read S, one adding that a blotted L cannot be excluded.)"),
        "people": [{"id": P[6], "basis": "event"}, {"id": P[7], "basis": "event"}],
    })
    src.append({
        "id": M363, "image": M363, "thumb": "mediacat/363_t.jpg", "on_server": True,
        "caption": (CAP1950 + " 1950 UNITED STATES CENSUS, Indiana, Madison County, city of ALEXANDRIA, "
            "Enumeration District 48-77, sheet 22, lines 20-24: 720 W. Adams, serial 187, the household of "
            "'Kilgore, Frederick E.', HEAD, with 'Margaret' WIFE, 'Jerry L.' SON, 'Sandra A.' DAUGHTER and "
            "'William D.' SON. This is FRED KILGORE (ahn 14) in his own household forty-two years after "
            "the birth certificate registered as image 360, and it names his wife (ahn 15, MARGARET HATTON) "
            "and three children. The three children are the brothers and sister of ahn 7 CAROLYN SUE "
            "KILGORE, who by April 1950 was already enumerated as a wife in the Knotts household of image "
            "362 - the two sheets corroborate each other and independently confirm the sibling set (Jerry "
            "Lee, Sandra Ann, William Dale) that the 7 Sep day run had only from a memorial page. Rows 19 "
            "and 25-26 belong to the neighbouring Collins and Keltner households and are transcribed only "
            "as the household boundary. Both blind readers reported, unprompted, that the crop held eight "
            "rows rather than the four the orchestrator intended, and both read all eight; both passed "
            "every control and both recorded CONFIDENCE high."),
        "repository": "National Archives and Records Administration, 1950census.archives.gov (free public IIIF); captured 7 Sep 2026 under RT0012",
        "citation": ("1950 U.S. census, Madison County, Indiana, population schedule, Alexandria, "
            "enumeration district 48-77, sheet 22, lines 20-24, Frederick E. Kilgore household; NARA, "
            "1950census.archives.gov; captured 7 Sep 2026 after the route line was written."),
        "transcription": ("19  [ditto], Larry J. - Son      20  720 W. Adams | 187- | No. | Kilgore, "
            "Frederick E. - Head      21  [ditto], Margaret - Wife      22  [ditto], Jerry L. - Son      "
            "23  [ditto], Sandra A. - Daughter      24  [ditto], William D. - Son      25  Keltner, "
            "Shreve B. - Head      26  [ditto], Mayme E. - Wife    (The street initial before 'Adams' is "
            "disputed between the readers - W or N for one, W or a looped H for the other; the serial "
            "'187-' and the 'No.' are agreed. Ages, race and birthplaces fall outside the read crop and "
            "are the orchestrator's magnified read.)"),
        "people": [{"id": P[14], "basis": "event"}, {"id": P[15], "basis": "event"}],
    })
    src.append({
        "id": M364, "image": M364, "thumb": "mediacat/364_t.jpg", "on_server": True,
        "caption": ("CAPTURED 6 Sep 2026 02:38 ET under route RT0002 ('Jessamine County, Kentucky will "
            "books and their indexes, 1799-1850: every HUNTER testator, read for a son Thomas', written "
            "02:00:39 ET, before the capture - check P), and registered 8 Sep 2026. WILL OF SAMUEL HUNTER "
            "SENIOR, Jessamine County, Kentucky, Will Book G, page 526, dated 29 Nov 1848. RESEARCH "
            "CONTEXT ONLY - it names no person on the chart. It is the first product of the Thomas Hunter "
            "standing dig to reach the record, and what it settles is negative: in the four regions read "
            "blind by two strong readers the will names, of its own family, only MARY HUNTER, HANNAH "
            "HUNTER, a NANCY whose married surname begins Gib- (one reader reads GIBONY, the other will "
            "not resolve past 'Gib' plus a vowel plus a nasal), and a SAML HUNTER. NO THOMAS is named in "
            "any blind-read region. The will does NOT exclude a son Thomas: it leaves the place to be sold "
            "at the women's death and 'Equally divided amongst all my Children or their heirs' without "
            "listing them, so the determinate record for this line is the ESTATE SETTLEMENT, not the will. "
            "COVERAGE IS PARTIAL AND NO NEGATIVE IS CLAIMED: four line-regions of roughly fifteen were "
            "read under controls; the rest is the orchestrator's magnified read only. The relationship "
            "word standing between 'my' and 'Saml Hunter' is UNRESOLVED - four independent strong readers "
            "over two rounds read it as 'Law' or 'saw' and every one of them affirmatively excluded 'son' "
            "on stroke evidence, so no parent-child link is taken from this page."),
        "repository": "FamilySearch, Jessamine County, Kentucky probate records (Will Books F-G), film frame 644; captured 6 Sep 2026 under RT0002",
        "citation": ("Jessamine County, Kentucky, Will Book G, page 526, will of Samuel Hunter Senior, "
            "dated 29 Nov 1848; FamilySearch, Kentucky Probate Records 1727-1990, Jessamine County Will "
            "Books F-G, image 644; captured 6 Sep 2026 after the route line was written."),
        "transcription": ("In the Name of God Amen / Know all men by these presents that I Samuel Hunter "
            "[final letter disputed: Hunter / Hunten] Senr being of sound minde but feble in body do "
            "d[i/e]vise this my last Will & Testament, Towit, I wish Nancy Gib[---] Mary Hunter and Hannah "
            "Hunter to Retain possission of the place during their life time, and at their death the place "
            "must be sold and Equally divided amongst all my Children or their heirs - All my Personal "
            "property I wish to be Equally divided amongst the other Children - I have given some of the "
            "Children more than others I do not know how much, My desire is that they shall all give a "
            "just and correct account of all they have received so that in a final settlement they will "
            "all be placed on an Equallity, I wish my [UNRESOLVED WORD: Law / saw; 'son' excluded by four "
            "strong readers] Saml Hunter to Remain here with the girls and provide for the family and "
            "share with them in any profits that may accrue from the Cultivation of the place, Given under "
            "my Hand & seal this the 29th day of Novr 1848 - Witnesses / Saml Hunter (his mark) (Seal)   "
            "[Only the four bracketed-and-quoted regions carry two strong controlled readers; the "
            "remainder of this transcription is the orchestrator's magnified read and is not evidence.]"),
        "people": [{"id": P[64], "basis": "context"}],
    })
    json.dump(src, open(os.path.join(REC, "sources.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("sources ->", len(src))

    # the will has no event, so its context placement is written on the person directly (check S)
    pers = json.load(open(os.path.join(REC, "persons.json"), encoding="utf-8"))
    hit = 0
    for p in pers:
        if p.get("ahn") and p["ahn"][0] == 64:
            p["source_ids"] = sorted(set((p.get("source_ids") or []) + [M364])); hit += 1
    assert hit == 1, hit
    json.dump(pers, open(os.path.join(REC, "persons.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("persons -> ahn 64 carries", M364[:30])

    ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
    n = max(int(e["event_id"][1:]) for e in ev)
    E6, E7, E14, E15 = (f"E{n+i:04d}" for i in range(1, 5))
    ev.append({
        "event_id": E6, "type": "household", "person_ahn": 6, "person_name": "Cecil Duane Knotts",
        "date": "1950-04", "date_precision": "month",
        "place": "Monroe Township, Madison County, Indiana", "source_ids": [M362],
        "confidence": "CONFIRMED",
        "quote": "294 | Yes | 83 | Knotts, Duane C. | Head",
        "basis": ("1950 census, Monroe Township, Madison County, Indiana, E.D. 48-84, sheet 32, line 10 "
            "(image 362). The surname, the given name and initial, and the relationship word HEAD were "
            "read blind by cowork-opus and cowork-fable with padded controls; both passed all four "
            "controls and agreed. His wife on line 11 is Carolyn S (E-next). This is his first record of "
            "any kind: E0140 rests on the family card narrative. NOT blind-read: the age, race, "
            "marital-status and birthplace columns lie outside the read crop and are the orchestrator's "
            "magnified read. The order of his names is inverted against the chart's Cecil Duane Knotts, "
            "which is ordinary in this schedule."),
        "read_by": "Blind engine read kn1950-mon-l10: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    ev.append({
        "event_id": E7, "type": "household", "person_ahn": 7, "person_name": "Carolyn Sue Kilgore",
        "date": "1950-04", "date_precision": "month",
        "place": "Monroe Township, Madison County, Indiana", "source_ids": [M362],
        "confidence": "CONFIRMED",
        "quote": "[ditto rule], Carolyn S | wife",
        "basis": ("1950 census, Monroe Township, Madison County, Indiana, E.D. 48-84, sheet 32, line 11 "
            "(image 362), the line below Duane C. Knotts, with the surname carried down as a ditto rule. "
            "The given name Carolyn, the middle initial and the relationship word WIFE were read blind by "
            "cowork-opus and cowork-fable; both passed all four controls and agreed on Carolyn and on "
            "wife. THE MIDDLE INITIAL IS OVER-INKED: both readers read S, and one records that a blotted "
            "L cannot be excluded from the strokes - carried as read, not smoothed. This is her first "
            "record of any kind: E0157 rests on the family card narrative. NOT blind-read: age, race, "
            "marital status and birthplace, which lie outside the read crop."),
        "read_by": "Blind engine read kn1950-mon-l11: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    ev.append({
        "event_id": E14, "type": "household", "person_ahn": 14, "person_name": "Fred Kilgore",
        "date": "1950-04", "date_precision": "month",
        "place": "720 W. Adams, Alexandria, Madison County, Indiana", "source_ids": [M363],
        "confidence": "CONFIRMED",
        "quote": ("720 W. Adams | 187- | No. | Kilgore, Frederick E. | Head // [ditto], Margaret | Wife // "
            "[ditto], Jerry L. | Son // [ditto], Sandra A. | Daughter // [ditto], William D. | Son"),
        "basis": ("1950 census, Alexandria, Madison County, Indiana, E.D. 48-77, sheet 22, lines 20-24 "
            "(image 363). Read blind by cowork-opus and cowork-fable; both passed every control, both "
            "recorded CONFIDENCE high, and both reported unprompted that the crop held eight rows rather "
            "than the four the orchestrator had intended - they read all eight and agree row for row. The "
            "household is bounded by the serial numbers: 187 at line 20 and 188 at line 25 (Keltner). "
            "Frederick E. Kilgore here is the Frederick Earle Kilgore born 14 Feb 1908 at Alexandria on "
            "image 360. His three children named here - Jerry L., Sandra A. and William D. - are the "
            "siblings of ahn 7 Carolyn Sue Kilgore, who by April 1950 was enumerated as a wife on image "
            "362; the two sheets independently confirm the sibling set the day run had only from a "
            "memorial page. The street initial before Adams is disputed between the readers (W or N for "
            "one, W or a looped H for the other). NOT blind-read: ages, race and birthplaces."),
        "read_by": "Blind engine reads kn1950-alx-l20 and kn1950-alx-l2124: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    ev.append({
        "event_id": E15, "type": "household", "person_ahn": 15, "person_name": "Margaret Hatton",
        "date": "1950-04", "date_precision": "month",
        "place": "720 W. Adams, Alexandria, Madison County, Indiana", "source_ids": [M363],
        "confidence": "CONFIRMED",
        "quote": "[ditto], Margaret | Wife",
        "basis": ("1950 census, Alexandria, Madison County, Indiana, E.D. 48-77, sheet 22, line 21 (image "
            "363), the line below Frederick E. Kilgore, surname carried as a ditto rule. Read blind by "
            "cowork-opus and cowork-fable, both controls passed, both CONFIDENCE high, agreed. THE SHEET "
            "GIVES NO MAIDEN NAME AND NO INITIAL: the identification of this Margaret as ahn 15 Margaret "
            "Hatton rests on her being the wife of Frederick E. Kilgore at Alexandria in April 1950, not "
            "on anything the document says about her own family. NOT blind-read: age, race, birthplace."),
        "read_by": "Blind engine read kn1950-alx-l2124: cowork-opus and cowork-fable, controls passed, agreed.",
    })
    json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("events ->", len(ev), [E6, E7, E14, E15])

    rd = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
    def R(rid, mid, region, scale, text, note, targets):
        w, h = dims[mid]; x, y, ww, hh = region
        rd.append({"reading_id": rid, "image": mid, "image_sha256": sha[mid],
                   "box_fractional": [round(x/w, 4), round(y/h, 4), round((x+ww)/w, 4), round((y+hh)/h, 4)],
                   "scale": scale, "text_read": text, "note": note,
                   "hand": "handwritten", "engine_targets": targets})
    R(E6 + "-line10", M362, [211, 1727, 1278, 188], 3,
      "294 | Yes | 83 | Knotts, Duane C. | Head",
      ("cowork-opus and cowork-fable, four padded controls each (Indiana, Madison, Monroe, 48-84), all "
       "passed, agreed. Both readers derived the surname's final letter from the writer's own s in 'Yes' "
       "against his open-bowl a. The marginal distance note on the same line is disputed ('3.6 mi / on "
       "left' against '3 1/2 mi / on le[y/f]t') and is not registered."), ["kn1950-mon-l10"])
    R(E7 + "-line11", M362, [211, 1779, 1278, 188], 3,
      "[ditto rule], Carolyn S | wife",
      ("cowork-opus and cowork-fable, four padded controls each, all passed, agreed on Carolyn and on "
       "wife. The middle initial is over-inked: both read S; one records that a blotted L cannot be "
       "excluded. Both independently noted that the surname box holds a ditto rule and not writing."),
      ["kn1950-mon-l11"])
    R(E14 + "-line20", M363, [361, 2386, 1298, 188], 3,
      "720 W. Adams | 187- | No. | Kilgore, Frederick E. | Head",
      ("cowork-opus and cowork-fable, four padded controls each (Indiana, Madison, Alexandria, 48-77), all "
       "passed, agreed on the surname, the given name and initial, the serial and the relationship word. "
       "The street initial before 'Adams' is disputed (W or N against W or a looped H) and is carried as "
       "read."), ["kn1950-alx-l20"])
    R(E14 + "-household", M363, [293, 2385, 1434, 519], 2,
      ("19 [ditto], Larry J. - Son // 20 Kilgore, Frederick E. - Head // 21 [ditto], Margaret - Wife // "
       "22 [ditto], Jerry L. - Son // 23 [ditto], Sandra A. - Daughter // 24 [ditto], William D. - Son // "
       "25 Keltner, Shreve B. - Head // 26 [ditto], Mayme E. - Wife"),
      ("cowork-opus and cowork-fable, four padded controls each, all passed, both CONFIDENCE high, agreed "
       "row for row. Both reported unprompted that the crop held eight rows and not the four the "
       "orchestrator intended, and both read the extra rows rather than guessing at the boundary; rows 19 "
       "and 25-26 belong to the neighbouring households and fix where the Kilgore household begins and "
       "ends."), ["kn1950-alx-l2124"])
    R("SH1848-testator", M364, [624, 314, 1902, 127], 3,
      "Know all men by these presents that I Samuel Hunte[r/n] Senr",
      ("cowork-opus and cowork-fable, three word controls each (God, Amen, Witnesses), all passed. They "
       "DISAGREE on the surname's final letter: opus counts one shoulder and reads r, fable counts two "
       "full peaks matching the writer's n in 'men' and reads n. Recorded as disputed. The surname reads "
       "HUNTER twice elsewhere on the same page (Mary Hunter, Hannah Hunter), where both readers agree. "
       "The first round of this target was VOID on a flourished folio numeral used as a control - the "
       "orchestrator's error, re-asked with word controls."), ["sh1848-will-testator"])
    R("SH1848-daughters", M364, [596, 426, 1988, 263], 3,
      ("being of sound minde but feble in body do d[i/e]vise this my last Will & Testament, Towit, I wish "
       "Nancy Gib[ony / -unresolved-] Mary Hunter and Hannah Hunter to Retain possission of the place "
       "during their life time, and at their death the place must be sold and"),
      ("cowork-opus and cowork-fable, three word controls each, all passed, agreed on every word but "
       "Nancy's surname. Fable reads GIBONY letter by letter; opus resolves only 'Gib' plus a vowel plus "
       "a nasal and refuses to pick, ruling out a terminal y or g on the ground that the word carries no "
       "descender where this hand's y always does - the two readers therefore also disagree about whether "
       "the name ends in y. Carried unresolved. MARY HUNTER and HANNAH HUNTER are agreed by both."),
      ["sh1848-will-daughters"])
    R("SH1848-relword", M364, [865, 1065, 350, 170], 4,
      "my [Law / saw - UNRESOLVED; both readers exclude 'son']",
      ("The word standing between 'my' and 'Saml Hunter'. cowork-opus and cowork-fable on a dedicated "
       "high-magnification crop, three word controls each, all passed. They disagree on the first letter "
       "(opus: a looped ascender with a closed basal loop, so L; fable: a pointed initial s matching the s "
       "of 'settlement' on the line above) and AGREE on the rest: a closed bowl (a) and a final letter of "
       "two downstrokes turning at the BASELINE with a terminal that stops at x-height, which is this "
       "writer's w and the inverse of his n. Both state independently and unprompted that the word is NOT "
       "'son' - a son reading needs a top-turning n, and the strokes turn at the bottom. Two earlier "
       "readers on the wider crop reached the same conclusion by the same route. NO PARENT-CHILD LINK IS "
       "TAKEN FROM THIS PAGE. The orchestrator's own unblind read of this line had been 'my son Saml "
       "Hunter'; four strong readers refused it."), ["sh1848-will-relword"])
    json.dump(rd, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("readings ->", len(rd))
    print("EVENT_IDS", json.dumps({"ahn6": E6, "ahn7": E7, "ahn14": E14, "ahn15": E15}))

if __name__ == "__main__":
    main()
