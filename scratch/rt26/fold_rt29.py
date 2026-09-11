# -*- coding: utf-8 -*-
"""RV014 (verifier, opus) and RV015 (second opinion, fable) - both valid, both decoys
caught - and the corrections they forced. Nothing here is smoothed; each change names
what was wrong and who found it."""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")

PLACE_NOTE = (
 " CORRECTION, RV014 (verifier): THE PLACE IS AN INFERENCE, NOT A READING. The return "
 "does not say where the ceremony happened. 'Rush County, Indiana' is the county that "
 "ISSUED the licence and in which the return was FILED - the return sits under the "
 "printed heading 'Indiana, to-wit, Rush County:', which is the jurisdiction of the "
 "filing. The inference is conventional and almost certainly right; it is an inference "
 "all the same and is labelled one here.")

SRC_FIX_OLD = ("The page is one of four entries on the opening; the "
   "other three concern Wiley x Murray, Smelser x Hinchman and Ayers x Kiser and are no "
   "part of this record.]")
SRC_FIX_NEW = ("The page is one of four entries on the opening; the other three concern "
   "other couples entirely and are no part of this record. CORRECTION, RV015 (second "
   "opinion): an earlier draft of this note named the first of them 'Wiley x Murray'. The "
   "two reviewers read that margin differently from each other - opus 'Lewis J Wiley TO "
   "Fanny Murray', fable 'Lewis S. Wiley TO Fanny Furray' - on an entry nothing in this "
   "record depends on and which nobody read under controls. The names are withdrawn "
   "rather than picked between.]")


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


def main():
    ev = jload("events.json")
    n = 0
    for e in ev:
        if e.get("event_id") in ("E0326", "E0327", "E0328"):
            e["note"] = (e.get("note") or "") + PLACE_NOTE
            n += 1
        if e.get("event_id") == "E0326":
            # the officiant's middle initial is NOT a registered reading: the cowork-opus
            # run VOIDed on a control and reported the crop clipped the capitals. The
            # verifier independently said D and L are not separable in this hand. The
            # quote must not assert what nothing read.
            e["quote"] = ("This Certifies, That I joined in marriage as Husband and Wife, "
                          "Joseph Knotts and Susannah Sherry, on the 27th day of September "
                          "1871. Samue[l] [D/L]. Harlan")
            e["note"] = e["note"] + (
              " CORRECTION, RV014: the quote first gave the signature flatly as 'Samuel D. "
              "Harlan'. THE MIDDLE INITIAL IS NOT READ. Its target was put to both strong "
              "readers and only one vote survives: cowork-opus VOIDED on a control and "
              "reported, unprompted, that the crop CLIPPED THE TOPS OF ALL THREE CAPITALS - "
              "the orchestrator's crop, proved by eye and still wrong, the fourth session "
              "running in which a blind reader has caught a clipped crop of mine. On the "
              "part it could see it read L where cowork-fable read D. The verifier, looking "
              "at the full page, said the two are not separable in this hand at this "
              "resolution and that there is no second specimen of this signer's capitals on "
              "the opening to calibrate against. The initial is carried as [D/L] and the "
              "reading is NOT registered (check Q: one passing reader is not two). A re-ask "
              "on a re-cut crop is owed.")
    jsave("events.json", ev)
    print("events: place-inference note on %d; E0326 quote corrected" % n)

    idn = jload("identities.json")
    for i in idn:
        if i.get("identity_id") not in ("ID011", "ID012"):
            continue
        for f in i.get("facts", []):
            if f.get("type") == "place":
                f["claim"] = (
                  "NOT A NAME: the marriage is in RUSH COUNTY, and Joseph Knotts's household "
                  "is in Rush County through 1880 - the 1880 Union Township household "
                  "recorded in C038/C066's evidence has Joseph Knotts with wife Sue and "
                  "daughters Pearl, Lela F., Flora and Cora. THIS FACT IS WEAKER THAN IT "
                  "LOOKS AND RV015 (second opinion) FOUND WHY: the 1900 census read gives "
                  "Pearl born DECEMBER 1880, six months AFTER the June 1880 enumeration that "
                  "is supposed to list her. Both cannot be true of one child - either the "
                  "1880 'Pearl' is a different child, or one of the two reads is wrong. The "
                  "contradiction is unresolved. This fact rests on an INDEX lookup, not on a "
                  "registered image, and after RV015 it is demoted from supporting "
                  "corroboration to a LEAD that itself needs checking.")
            if f.get("type") == "name" and "1951" in f.get("claim", ""):
                f["claim"] = f["claim"] + (
                  " RV014 AND RV015 BOTH FLAGGED ITS LIMIT, correctly: that 1951 licence is "
                  "an INDEX entry with NO IMAGE in the record (image_pending), so its "
                  "parentage statement cannot be checked against any page. It is one of two "
                  "legs of this identification and it is the weaker leg. RV014 separately "
                  "found that the 1951 source's own caption - written before this session - "
                  "promotes the bare index locality 'Madison, Indiana' to 'Madison County' "
                  "(Madison, Indiana is also a city, in Jefferson County) and asserts a "
                  "previous wife Lydia dead in 1949 with nothing behind it. Those are "
                  "pre-existing defects in that source entry, found here and recorded, not "
                  "introduced by this session and not repaired by it.")
        i["note"] = (i.get("note") or "") + (
          " REVIEWED: RV014 (verifier, opus) and RV015 (second opinion, fable), both valid, "
          "both decoys caught. RV015 was asked directly whether these facts establish the "
          "identification or would equally fit a different couple of the same names, and its "
          "answer is recorded rather than argued with: 'the identification is plausible, "
          "coherently argued, and weaker than CONFIRMED makes it sound' - because the "
          "exhaustive sweep and the 1951 licence both live OUTSIDE the review package and "
          "could not be audited from it. Its own formulation is adopted here: the events are "
          "CONFIRMED FOR THE PERSONS NAMED ON THE RECORD, and the attachment of those persons "
          "to ahn 48/49 is an argued identification. What would settle it outright is the "
          "1880 Union Township page itself, captured and read - named as the next route.")
    jsave("identities.json", idn)
    print("identities: ID011/ID012 corrected on the place fact and the 1951 leg")

    src = jload("sources.json")
    for s in src:
        if s.get("id", "").startswith("media/379") and SRC_FIX_OLD in (s.get("transcription") or ""):
            s["transcription"] = s["transcription"].replace(SRC_FIX_OLD, SRC_FIX_NEW)
            s["review_note"] = (
              "RV014 (verifier, opus) and RV015 (second opinion, fable), both valid, both "
              "decoys caught, both attacking the write-up. What they confirmed against the "
              "pixels: the image is 4908x4119 and 20x17=340 tiles is internally consistent; "
              "the opening carries four entries and this is the fourth; the margin index, the "
              "Know-Ye line and the return all read Joseph Knotts and Susannah Sherry; the "
              "licence is the 25th, the filing the 30th, the marriage the 27th; 'Susannah' "
              "carries a full-height terminal h in all three instances; and the transcription "
              "reproduces the presence of 'ss:' on the licence heading and its absence on the "
              "return heading, which RV014 noted would have been easy to get wrong. What they "
              "took out is recorded on the events and the identity blocks: the place is an "
              "inference from the licensing jurisdiction, the officiant's middle initial is "
              "not read, the other three entries on the opening are no longer named, and the "
              "Rush County bridge carries an unresolved Pearl/December-1880 contradiction. "
              "TWO PROTOCOL DEFECTS THEY FOUND IN THE REVIEW MACHINERY ITSELF, recorded as "
              "engineering debt and not as findings about the family: (1) every item shipped "
              "with an EMPTY readings array although reading_id is set on all three events, "
              "so neither reviewer could check a single text_read against its box - this is "
              "the same defect section 20 recorded and believed fixed; (2) the media FILENAMES "
              "inside the blind package spell out the year, county, state and both surnames, "
              "so a review package hands the reviewer much of the answer before a pixel is "
              "opened.")
    jsave("sources.json", src)
    print("sources: media/379 transcription corrected, review_note added")


if __name__ == "__main__":
    main()
