# -*- coding: utf-8 -*-
"""Fixes for the four gate failures the first publish after the ahn 56/57 surgery found.

1. CHECK S (attribution). P0048 was minted for the PERSON standing at ahn 56, and that
   person is Charles M. Leer - the chart had his name and his role wrong, not his
   humanity. The id follows the human, not the slot, so P0048 is pinned to him by label
   now that he is off the chart, and the new man at ahn 56 keeps the fresh P0194. Then
   every document that renders on one of these four people is given a people list.
2. CHECK T (exhaustion). The two disputed readings get their `exhausted` blocks - and
   writing them meant actually doing the exemplar hunt, which is the point of the check.
3. VERIFICATION GATE. The six CONFIRMED single-source events get the reading_id that
   backs each of them.
"""
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M376 = ("media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_"
        "Alexandria_Madison.jpg")
M377 = ("media/377_1900_census_Pipe_Creek_Madison_IN_ED106_sheet13_Leer_household_"
        "Kilgore_stepsons.jpg")
M140 = "media/140_Slevin_Tipton_p185_Kilgore_Leer_1889.jpg"
M141 = "media/141_Slevin_Tipton_p517_Leer_Kilgore_1889.jpg"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


# --- 1. idmap: pin P0048 to the man it was minted for --------------------------
idmap = jload("idmap.json")
idmap["by_label"]["charles m. leer"] = "P0048"
jsave("idmap.json", idmap)
print("idmap: 'charles m. leer' pinned to P0048 (the id follows the human, not the slot)")

# --- 1b. sources: who each document renders on ---------------------------------
PEOPLE = {
    M376: [{"id": "P0028", "basis": "subject"},
           {"id": "P0194", "basis": "named as the decedent's father"},
           {"id": "P0049", "basis": "named as the decedent's mother"}],
    M377: [{"id": "P0028", "basis": "subject"},
           {"id": "P0049", "basis": "his mother, the wife of the head"},
           {"id": "P0048", "basis": "the head of the family, his step-father"}],
    M140: [{"id": "P0048", "basis": "groom"},
           {"id": "P0049", "basis": "bride"}],
    M141: [{"id": "P0048", "basis": "groom"},
           {"id": "P0049", "basis": "bride"}],
}
src = jload("sources.json")
for s in src:
    if s.get("id") in PEOPLE:
        s["people"] = PEOPLE[s["id"]]
jsave("sources.json", src)
print("sources.json: people lists written for 140, 141, 376, 377")

# --- 2. check T: the exhaustion blocks -----------------------------------------
EXH = {
 "RT21-376-father-name": {
   "same_hand_search": (
     "SEARCHED, AND THE ANSWER IS THAT NO EXEMPLAR EXISTS ON THIS SHEET. The section of "
     "the certificate written by this hand - the personal and statistical particulars, the "
     "burial line and the undertaker's line - was gone over word by word for another "
     "capital G or capital H. Its written words are: Madison, R.R. #1, Alexandria, the "
     "decedent's own name, Male, White, Married, Laura Kilgore, Farmer, Windfall Ind., the "
     "disputed name, Indiana (twice), Mary Miser, Imogene Fleen[e/o]r, alexandria, the "
     "unresolved cemetery name, May, Davis & Strie[d]er, Yes. Not one of them begins with G "
     "or H, and the only capital H on the page is the printed word HUSBAND. The two other "
     "hands on the sheet (the physician's signature and the health officer's) are different "
     "hands and cannot calibrate this one. There is nothing on this document to compare the "
     "letter with, which is exactly why neither reader could settle it and why the dispute "
     "is real rather than a failure to look."),
   "second_instance": (
     "NO. The father's name is written once. The surname Kilgore occurs three more times on "
     "the sheet (the decedent's own name, the wife's name, and nowhere else) but the given "
     "name does not recur, and no other word in this hand starts with the contested letter."),
   "independent_route": (
     "C063, and it does not need the word at all. The man's own records name him in another "
     "clerk's hand: the 1880 census of Tipton County for a Kilgore household with a wife "
     "Mary and a son Joseph aged about 2 (Joseph is born June 1878 per image 377), and the "
     "Kilgore x Miser marriage in Tipton or Howard County about 1875-78. Ancestry's own "
     "index of THIS certificate already reads the name Gilbert - a fourth independent look "
     "at the same ink. Nothing on the chart waits on the letter: the man, his county, his "
     "wife and his son are the same under either spelling.")},
 "RT21-376-burial": {
   "same_hand_search": (
     "SEARCHED. The obstruction is not the hand, it is the printed form: the cemetery name "
     "is written on the line BELOW the printed label 'PLACE OF BURIAL OR REMOVAL', so the "
     "word's ascender zone sits inside the printed capitals and ink cannot be separated from "
     "type. cowork-fable enlarged its own crop to 8x and reported that the limit is the "
     "near-bi-level scan and not the magnification; cowork-opus reported that the capital's "
     "stem is present and its upper half is not, and that P, R and F cannot be separated. "
     "The word 'View' and the word 'Cemetery' beside it are in the same hand and were read "
     "cleanly, which is what shows the failure is local to that one word."),
   "second_instance": (
     "NO. The cemetery is named once. The town 'alexandria' is written twice on the sheet "
     "and both instances were read, which is how the town is known and the cemetery is not."),
   "independent_route": (
     "The cemetery's own burial register, and Find a Grave, which has this family at Park "
     "View Cemetery, Alexandria (memorials 96796430 for his son Fred and 184319066 for his "
     "granddaughter Carolyn) - a lead this session did not work and did not write into the "
     "record. Either names the ground without needing the word. The burial DATE, 29 May "
     "1937, was read cleanly by both readers and is what the event actually claims.")},
}
reads = json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8"))
n = 0
for r in reads:
    if r.get("reading_id") in EXH:
        r["exhausted"] = EXH[r["reading_id"]]
        n += 1
json.dump(reads, open(os.path.join(REC, "readings.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
print("readings.json: %d exhaustion blocks written" % n)

# --- 3. the reading behind each CONFIRMED single-source event -------------------
BACKING = {
 "E0316": "RT21-376-age",
 "E0320": "RT21-376-spouse",
 "E0321": "RT21-376-burial",
 "E0322": "RT23-377-line72-elmer",
 "E0323": "RT23-377-line68-wife",
 "E0317": "RT21-376-father-name",
 "E0318": "RT21-376-birthplace",
}
ev = jload("events.json")
n = 0
for e in ev:
    if e.get("event_id") in BACKING:
        e["reading_id"] = BACKING[e["event_id"]]
        n += 1
    # E0319, the occupation, has NO target reading of its own and is downgraded
    # rather than propped up: "Farmer" was one of the four same-hand CONTROLS on
    # this document, so eight readers transcribed it identically and every one
    # passed - but a control is not a target, it was never asked as a question,
    # and the record does not get to count a control as a reading.
    if e.get("event_id") == "E0319":
        e["confidence"] = "PROBABLE"
        e["note"] = (
            "PROBABLE, not CONFIRMED, and the reason is a rule and not a doubt: the word "
            "'Farmer' was used as one of the four same-hand single-word CONTROLS on this "
            "document, so eight independent strong readers transcribed it and all eight "
            "passed - but a control is not a target. It was never put as a question, so "
            "there is no reading to cite, and the record does not count a control as a "
            "reading. A two-reader target read of the occupation line is owed and is "
            "cheap. || " + str(e.get("note") or ""))
        n += 1
jsave("events.json", ev)
print("events.json: reading_id set / confidence corrected on %d events" % n)
