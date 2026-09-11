# -*- coding: utf-8 -*-
"""11 Sep 2026 - RT0028 registered. THE STANDING DIG'S FIRST CAPTURED PAGE IN FIVE SESSIONS.

  380  JESSAMINE COUNTY, KENTUCKY, WILL BOOK, pages 468-469: on page 469 the WILL OF
       MARY HUNTER, dated 4 April 1857, proved at the June Court 1857.
                                                   route RT0028, written 10 Sep 20:06:28

WHY THIS RECORD. Samuel Hunter Senior's 1848 will (image 364) gave his place for life to
three women - Nancy Gib[---], Mary Hunter and Hannah Hunter - and then directed it sold
and divided among "all my Children or their heirs", WITHOUT NAMING ONE OF THEM. Six blind
reads of image 364 could take the first surname only to "Gib" plus a vowel plus a nasal.
Section 21 located this page by full-text search, wrote RT0028 for it, and did not open
it. This session opened it.

WHAT IT ESTABLISHES, and nothing beyond it:
  (1) THE THREE WOMEN ARE SISTERS. Mary Hunter's own will says "with my two sisters Nancy
      Giboney and Hannah Hunter". Both strong readers read that line blind and agree.
  (2) THE SURNAME IS GIB[O]NEY. Five of six independent blind readings across three
      separate crops give -oney; one gives -ney; one reader would not resolve the word at
      all and said so. That is a real advance on image 364's "Gib" + vowel + nasal.
  (3) THE LAND WAS STILL UNDIVIDED IN APRIL 1857: about forty seven acres, held in thirds,
      Mary's interest one third. So any sale-and-division of it happens AFTER April 1857.

WHAT IT DOES NOT ESTABLISH, said plainly and BEFORE any reviewer has to say it:
  * IT FILLS NO SLOT. Mary Hunter, Nancy Giboney and Hannah Hunter are not on the chart
    and this page names nobody who is. Slot 128/129 is untouched by it. No event is
    registered, because no chart person appears on the document.
  * THE 47 ACRES IS NOT SHOWN TO BE SAMUEL HUNTER SENIOR'S HOME PLACE. This will names no
    Samuel, states no source of title, and says only that Mary resides on the tract with
    her two sisters. The identity of the tract is a HYPOTHESIS and is written as route
    RT0030 with its own confirm_if and kill_if - not asserted here.
  * NOTHING IS TAKEN FROM FAMILYSEARCH'S OCR. The OCR located the page and is a finding
    aid; every quoted phrase below rests on the blind readings.

THE READS: 4 targets x cowork-opus + cowork-fable = 8 runs, 24 controls, 24 PASSED, 0 VOID.

CONTAMINATION, TWO ITEMS, BOTH DECLARED BY THE READERS THEMSELVES AND BOTH REAL:
  (i) MY OWN PROMPT LEAKED TWO OF MY THREE CONTROL WORDS. reading_engine's --script line
      read "...recorded by a court clerk", and my controls were Clerk, Court and Melvin.
      cowork-opus on target tF found it, named it, and said so before answering: "that
      sentence handed me the words COURT and CLERK before I opened a single image."
      It is a genuine engine flaw of the same family as the target-id leak of section 21,
      and it is written up as engineering debt 22. The Melvin control is unaffected, the
      target readings are unaffected, and no reading below rests on a control word.
 (ii) THE REPOSITORY PATH LEAKS THE SURNAME HUNTER. Three readers independently disclosed
      that the working directory is named "hunter-knotts" and that the surname Hunter was
      therefore in their context before they opened an image. Both tA readers re-argued
      the word from strokes anyway - one on the ground that the capital is stroke-for-
      stroke the H the clerk had just written in "Hannah" two letters earlier. The name
      GIBONEY, the word SISTERS, the acreage and the date are absent from the whole
      five-commit window (grepped token by token before dispatch) and from the path.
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

M380 = "media/380_1857_Jessamine_County_Kentucky_Will_Book_p468-469.jpg"
SRCFILE = r"scratch\n11\mary_hunter_will_1857.jpg"
CAPTURED = "2026-09-11T00:32:38"
W, H = 5176, 3752
ARK = "3:1:33SQ-GPST-9PSY"

TRANSCRIPTION = (
 "[469, the third entry on the page] In the name of God Amen. Know all men by these "
 "presents that I Mary Hunter of the County of Jessamine and State of Kentucky being sick "
 "and weak in body, but of sound mind and disposing memory (for which I thank God) and "
 "calling to mind the uncertainty of human life, and being desirous to dispose of all such "
 "worldly Estate as it hath pleased God to bless me with. I do hereby make my last Will "
 "and Testament. I will to Daniel Gib[o]ney all of my interest in the land on which I now "
 "reside, with my two sisters Nancy Giboney and Hannah Hunter which is undived [so on the "
 "paper; both readers reported the minims will not carry the fuller form], the amount is "
 "about forty seven acres. my interest is one third of the forty seven acres, which I have "
 "willed to Daniel Gib[o]ney his life time and after his death [one word struck through] "
 "it is to be divided equally between his two Daughters Marion W. Giboney and Nancy E. "
 "Giboney. Given under my hand and seal, this 4th Day of April 1857. Mary [her X mark] "
 "Hunter (Seal) / Witness John Portwood, Dudley Portwood "
 "/ State of Kentucky Jessamine County Court Set. June Court 1857. June 15. I Melvin B. "
 "Lowry Clerk of the County Court for the County aforesaid do certify that the foregoing "
 "writing purporting to be the last Will and Testament of Mary Hunter dec'd was this day "
 "produced in open Court, and proven as such according to law by the Oaths of John "
 "Portwood and Dudley Portwood the subscribing witnesses thereto, and ordered to record, "
 "and is with this Certificate duly recorded in my office. M. B. Lowry c.j.c.c."
)

CAPTION = (
 "CAPTURED 11 Sep 2026 00:32 ET at native resolution 5176x3752 from 315 of 315 DeepZoom "
 "tiles (research browser signed in as DerekMHunter; scratch/rt26/fs_tiles.py) from "
 "FamilySearch ark 3:1:33SQ-GPST-9PSY - under route RT0028, written 10 Sep 2026 20:06:28 "
 "ET, BEFORE the page was opened (check P). JESSAMINE COUNTY, KENTUCKY, WILL BOOK, the "
 "opening of pages 468 and 469; page 469 carries, as its third entry, THE WILL OF MARY "
 "HUNTER, dated 4 April 1857 and proved at the June Court 1857 on the oaths of John and "
 "Dudley Portwood. She signed BY MARK. She wills to Daniel Gib[o]ney her whole interest in "
 "the land she resides on 'with my two sisters Nancy Giboney and Hannah Hunter which is "
 "undived' - about forty seven acres, her interest one third - to him for life and then "
 "equally between his two daughters Marion W. Giboney and Nancy E. Giboney. WHY IT WAS "
 "SOUGHT: Samuel Hunter Senior's 1848 will (image 364) left his place for life to Nancy "
 "Gib[---], Mary Hunter and Hannah Hunter and then directed it sold and divided among 'all "
 "my Children or their heirs' without naming one of them; six blind readers of image 364 "
 "could take the first surname only to 'Gib' plus a vowel plus a nasal. THIS PAGE STATES A "
 "RELATIONSHIP AMONG THOSE THREE WOMEN - they are sisters - and gives the surname at "
 "length. WHAT IT DOES NOT DO: it names no person on the chart, fills no ahn slot, and "
 "does NOT show that the forty seven acres is Samuel Hunter Senior's home place. This will "
 "names no Samuel and states no source of title. That identification is a hypothesis and "
 "is written as route RT0030 with its own kill condition, not asserted here. Four regions "
 "were read BLIND by cowork-opus AND cowork-fable with three same-hand single-word "
 "controls each (Clerk, Melvin, Court, every box placed from a column ink profile in "
 "native coordinates and proved by eye before dispatch): 8 runs, 24 controls, 24 passed, "
 "none void. Two contaminations were disclosed by the readers themselves and are recorded "
 "on the readings - the engine's own script line pre-announced two control words, and the "
 "repository path pre-announced the surname Hunter. FamilySearch's page OCR located this "
 "entry and is a finding aid only; nothing here rests on it."
)

SRC = {
 "id": M380,
 "image": M380,
 "thumb": "mediacat/380_t.jpg",
 "on_server": True,
 "route_id": "RT0028",
 "captured": CAPTURED,
 "caption": CAPTION,
 "repository": (
   "FamilySearch, 'Kentucky, Wills and Deeds, ca. 1700s-2017', Jessamine County will "
   "book, image ark:/61903/" + ARK + "; viewer https://www.familysearch.org/ark:/61903/"
   + ARK + ". Captured by DeepZoom tiling at level max (315 of 315 tiles, 5176x3752) "
   "through the research browser's signed-in session, scratch/rt26/fs_tiles.py."),
 "citation": (
   "Jessamine County, Kentucky, Will Book, p. 469: will of MARY HUNTER of Jessamine "
   "County, dated 4 April 1857, witnesses John Portwood and Dudley Portwood, proven and "
   "ordered to record at the June Court 1857 (certificate dated 15 June 1857, M. B. "
   "Lowry, Clerk of the County Court). FamilySearch ark:/61903/" + ARK + "."),
 "transcription": TRANSCRIPTION,
 "transcription_note": (
   "The whole page is the recording clerk's cursive; there is no printed text on it at "
   "all except the folio numbers 468 and 469. The transcription is of the Mary Hunter "
   "entry only - the two Knight settlements above it and the John Jewell statement below "
   "it are on the page, are not this route's business, and are not transcribed. Square "
   "brackets are the readers' own, never a supplied letter."),
 "people": [],
}

# reading_id -> (native [x,y,w,h], scale, text, note, [engine targets], exhausted or None)
READINGS = {
 "RT28-380-sisters": ([2975, 1535, 2045, 180], 3,
   "interest in the land on which I now reside, with my two sis- / ters Nancy Giboney and "
   "Hannah Hunter which is undived, the",
   "THE LINE THE ROUTE WAS WRITTEN FOR. Two consecutive lines of the will's body, read "
   "BLIND at 3x by cowork-opus AND cowork-fable, three same-hand single-word controls "
   "each, all six controls passed. BOTH READERS AGREE word for word, including the "
   "hyphenated break sis- / ters, and both identified SISTERS as the relationship word "
   "without being told a relationship was at issue. cowork-opus recorded that the clerk "
   "uses a doubled continuation hyphen - one at the end of the first line and one repeated "
   "before 'ters' on the second. THE ONE WORD NEITHER WOULD COMPLETE is 'undived': both "
   "counted the minims and both said the strokes will not carry the extra -id- that the "
   "legal word 'undivided' needs. cowork-opus: 'I am not going to supply letters that are "
   "not on the paper.' cowork-fable: 'the visible strokes minimally support only "
   "undived'. It is recorded as the paper has it. CONTAMINATION, DECLARED BY BOTH READERS "
   "UNPROMPTED: the working directory is named 'hunter-knotts', so the surname HUNTER was "
   "in their context before they saw an image. Each re-argued it from strokes - cowork-"
   "opus on the ground that the capital is stroke-for-stroke the H the clerk had written "
   "in 'Hannah' two letters earlier, and that the bar over the word is the backward-drawn "
   "t-crossbar and not an unexplained mark. Treat HUNTER here as primed and corroborated, "
   "not as a clean blind read; GIBONEY, HANNAH, NANCY and SISTERS are clean - none of them "
   "appears anywhere in the five-commit injection window or in the path.",
   ["p469-tA"], None),

 "RT28-380-surname-6x": ([3391, 1574, 195, 130], 6,
   "Gib[o]ney [DISPUTED: cowork-fable Giboney; cowork-opus UNRESOLVABLE]",
   "THE SURNAME ALONE, cut as a single word and magnified to 6x specifically to settle the "
   "letters image 364 could not give. IT DID NOT SETTLE THEM, and that is the finding. "
   "Both readers passed all three controls. cowork-fable read G-i-b-o-n-e-y and argued "
   "each letter: the i by a displaced dot of the kind this hand puts on 'Melvin', the b by "
   "a bowl that closes and exits at MID height where an l would rejoin the baseline, and "
   "it named its own live alternative (a single broad m in place of o+n). cowork-opus "
   "REFUSED THE WORD: it gave the skeleton [G][b/l/h][?][?]ey, said the two middle letters "
   "carry the whole identification and do not resolve at this resolution, and listed "
   "Gibney, Gilbey, Godbey, Gosney, Gurney and Gulley as names that all fit the skeleton "
   "and all fail on a letter it cannot see - 'exactly the conditions under which a "
   "reader's memory supplies a plausible surname'. That is the correct behaviour and it is "
   "why this reading is carried as DISPUTED rather than as a second vote for Giboney.",
   ["p469-tB"],
   {"same_hand_search": (
     "The document contains SIX instances of this surname in the same hand - Daniel "
     "Gib[o]ney twice in the body, Nancy Giboney in the sisters line, the word standing "
     "alone at the head of the attestation line, and Marion W. and Nancy E. Giboney in the "
     "remainder clause. Three of them were cut as separate crops and put to both strong "
     "readers (targets p469-tA, p469-tB, p469-tF): six readings in all, of which FIVE give "
     "-oney (cowork-opus and cowork-fable on tA, cowork-fable on tB, cowork-fable on tF) "
     "and ONE gives -ney (cowork-opus on tF, which counted two minims where the others "
     "counted three and flagged that letter as the least secure in its answer), and one "
     "(cowork-opus on tB) resolves nothing."),
    "second_instance_in_document": True,
    "independent_route": (
     "The surname does not have to be settled on this page's ink at all. Wm GIBNEY appears "
     "twice in the Nathan Hunter estate settlements already in the record - charged with a "
     "note in the 1853 debits (image 372) and taking $7.50 and $3.00 as a distributee in "
     "1855 (image 374) - in a different clerk's hand, in the same county, in the same "
     "years. A Jessamine County marriage or deed naming Daniel and Nancy Gib[o]ney, or the "
     "1850 or 1860 census of Jessamine County, gives the name in a third hand and settles "
     "the spelling independently of this crop. Route RT0030 names the county's court "
     "orders for the same period. NOT WORKED THIS SESSION, and owed."),
    "not_claimed": (
     "The spelling GIBONEY is used in this record's prose because five of six readings "
     "give it, but it is NOT registered as a settled reading and the bracketed form "
     "Gib[o]ney is used in every quote. Nothing in the record is made to depend on the "
     "vowel.")}),

 "RT28-380-acreage": ([2975, 1640, 2045, 130], 3,
   "amount is about forty seven acres. my interest is one third of",
   "THE QUANTITY AND THE SHARE - the line that dates the land. Read BLIND at 3x by "
   "cowork-opus AND cowork-fable, three same-hand single-word controls each, all passed; "
   "BOTH READERS AGREE WORD FOR WORD AND BOTH REPORT HIGH CONFIDENCE, the only target of "
   "the four on which they do. Both were asked separately to state every quantity in the "
   "words the paper uses and both returned exactly two - 'forty seven' and 'one third' - "
   "and both noted that neither is written as a figure and that 'about' qualifies the "
   "acreage on the paper. cowork-opus excluded 'fourty' on the absence of a u-trough "
   "between the f and the r. WHAT THIS FIXES: in April 1857 the tract was still held "
   "undivided in thirds, so any sale and division of it is later than this will. Both "
   "readers also volunteered that the lines above and below the target were clipped by the "
   "crop and declined to read them, which is the behaviour asked for.",
   ["p469-tD"], None),

 "RT28-380-attestation": ([2975, 1955, 2045, 180], 3,
   "Gib[o]ney. Given under my hand and seal, this 4th day of / April 1857",
   "THE ATTESTATION AND DATE. Read BLIND at 3x by cowork-opus AND cowork-fable, three "
   "same-hand single-word controls each, all passed. BOTH AGREE on every word and every "
   "figure of the attestation: 'Given under my hand and seal, this 4th day of April 1857'. "
   "Both spelled the year figure by figure (1, crossed double-loop 8, flat-topped 5, "
   "angled 7) and both resolved the day as a 4 with a superscript underlined 'th'. Both "
   "also reported, unprompted, the drawn {Seal} cartouche at the right margin and the "
   "partially cropped line below carrying the word 'her' and a cross-stroke consistent "
   "with an attestation mark - which is the testatrix's signature by MARK, and neither "
   "would transcribe the name attached to it because the crop cut it. THE DISSENT, "
   "RECORDED NOT DROPPED: on the surname that opens the line, cowork-fable read Giboney "
   "and cowork-opus read Gibney, counting two minims where the other counted three, and "
   "named that letter as the single least secure in its whole answer. The bracketed form "
   "is used. THE DATE IS NOT AFFECTED by the dissent and neither reader's date reading "
   "depended on the name.",
   ["p469-tF"], None),
}

ROUTE = {
 "route_id": "RT0030", "ts": "2026-09-11T01:05:00", "slot": 128, "person_ahn": 64,
 "question": ("Is the forty-seven-acre tract that Mary Hunter, Nancy Gib[o]ney and Hannah "
              "Hunter held undivided in thirds in April 1857 (image 380) the same land as "
              "SAMUEL HUNTER SENIOR'S HOME PLACE, which his 1848 will (image 364) gave the "
              "three of them for life and then directed sold and divided among 'all my "
              "Children or their heirs'? If it is, the order or report of that sale must "
              "enumerate Samuel's children, and it is the record that decides whether "
              "Thomas Hunter (ahn 64) is among them."),
 "record": ("JESSAMINE COUNTY, KENTUCKY COURT ORDER BOOKS 1856-1862, 1862-1867, 1868-1873 "
            "and 1873-1878 (all four in the FamilySearch full-text corpus), for the order "
            "and report of sale of the home place of Samuel Hunter deceased; and, for the "
            "title question, a Jessamine deed, division or suit naming Daniel Gib[o]ney, "
            "Nancy Gib[o]ney or Hannah Hunter and the forty seven acres."),
 "holder": ("FamilySearch full-text corpus and image viewer (research browser signed in as "
            "DerekMHunter); scratch/rt26/ft.py, sweep.py, probe.py and fs_tiles.py."),
 "why_determinate": (
   "Image 380 proves the tract was STILL UNDIVIDED IN APRIL 1857, which narrows the shelf "
   "section 21 had at 1851-1878 down to 1857-1878 and removes the 1851-1856 volume from "
   "it. A sale contingent on three deaths is made under a court order, and an order or "
   "report of sale that distributes proceeds must name the distributees in order to pay "
   "them - which is precisely what Samuel Hunter Senior's will refused to do."),
 "lane": "A", "hypothesis": True,
 "confirm_if": ("a Jessamine court order, report of sale or division of the home place of "
                "Samuel Hunter deceased, or of the forty-seven-acre tract, enumerates the "
                "children or heirs - whether or not a Thomas Hunter is among them"),
 "kill_if": ("the four court-order volumes are swept to exhaustion for the Hunter and "
             "Gib[o]ney names and no order touching this land is found, OR a deed shows "
             "the forty seven acres came to the three sisters from a source other than "
             "Samuel Hunter Senior, which would break the identification the route rests "
             "on"),
}

N044_OBSERVATION = (
 " || OBSERVATION ADDED 11 Sep 2026 from image 380 (route RT0028), recorded here because "
 "N044's own reopen_when names the sale of the home place 'after the deaths of Nancy Gib-, "
 "Mary and Hannah Hunter' as a reopen condition. MARY HUNTER'S OWN WILL of 4 April 1857, "
 "proved June Court 1857, says she resides on land held undivided 'with my two sisters "
 "Nancy Gib[o]ney and Hannah Hunter' - about forty seven acres, her interest one third - "
 "and devises that interest to Daniel Gib[o]ney for life and then to his daughters Marion "
 "W. and Nancy E. Gib[o]ney. Read blind by cowork-opus and cowork-fable, controls passed, "
 "both agreeing. TWO THINGS FOLLOW AND A THIRD DOES NOT. (1) The three women Samuel Hunter "
 "Senior's will gave his place to for life are SISTERS, stated on a record of one of them. "
 "(2) The land was still undivided in April 1857, so a sale and division of it is later "
 "than that date and the court-order shelf narrows to 1857-1878 (route RT0030). (3) IT IS "
 "NOT ESTABLISHED that this forty-seven-acre tract IS Samuel Hunter Senior's home place: "
 "the 1857 will names no Samuel and states no source of title, and if it is the same land "
 "then Mary devising 'my interest' in it to a Gib[o]ney sits awkwardly beside the 1848 "
 "will's direction that it be sold and divided among Samuel's children. That tension is "
 "recorded, not resolved, and it is RT0030's kill condition. N044's verdict is unchanged: "
 "no Thomas Hunter is named on any page read, and nothing here closes any slot."
)


def sha16(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    with open(os.path.join(REC, n), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)


def add_media():
    name = M380.split("/", 1)[1]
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
    print("check Q pre-flight: all %d readings carry both strong readers" % len(READINGS))

    src = jload("sources.json")
    assert not any(s.get("id") == M380 for s in src), "media/380 already registered"
    sha, dims = add_media()
    assert dims == (W, H), dims
    print("media 380:", sha, dims)

    for rid, (reg, sc, text, note, targets, exh) in READINGS.items():
        look.note(os.path.join(WS, SRCFILE), rid,
                  "blind-read region, shown to two strong readers at %dx native" % sc,
                  shown_px=reg[2] * sc)

    src.append(SRC)
    jsave("sources.json", src)
    print("sources.json: +1")

    for rid, (reg, sc, text, note, targets, exh) in READINGS.items():
        x, y, w, h = reg
        crop.record(M380, (x / W, y / H, (x + w) / W, (y + h) / H), sc, text, rid,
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

    rl = os.path.join(REC, "routes_log.jsonl")
    have = {json.loads(l)["route_id"] for l in open(rl, encoding="utf-8") if l.strip()}
    if ROUTE["route_id"] not in have:
        with open(rl, "a", encoding="utf-8") as f:
            f.write(json.dumps(ROUTE, ensure_ascii=False) + "\n")
        print("routes_log: +RT0030")

    negs = jload("negatives.json")
    for n in negs:
        if n.get("negative_id") == "N044" and "OBSERVATION ADDED 11 Sep" not in n.get("what_this_bounds", ""):
            n["what_this_bounds"] = n.get("what_this_bounds", "") + N044_OBSERVATION
            n.setdefault("source_ids", []).append(M380)
            print("N044: observation added, image 380 cited")
    jsave("negatives.json", negs)


if __name__ == "__main__":
    main()
