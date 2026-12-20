#!/usr/bin/env python3
"""Act on RV026, the verifier review of the new birth event, which DISAGREED.

WHAT THE VERIFIER FOUND. It caught its planted decoy, so the review is valid and
its other findings count. It confirmed the event's quote letter for letter and
confirmed that the cited reading's box really contains the text claimed. Then it
found something nobody had looked for: the record's own TRANSCRIPTION of this
certificate shows two fields as blank that are not blank on the document -
DATE OF DEATH, and BIRTHPLACE OF DECEASED, which it read as 'Madison Co'.

WHY THAT MATTERS MORE THAN A TYPO. The record was simultaneously asserting a
date of death from this sheet (E0340) and carrying a transcription of the same
sheet saying that field is empty. And the birth event registered an hour earlier
said in so many words that the sheet carries no birthplace for her. It does.

WHAT WAS DONE ABOUT IT, in the right order. The claim was checked against the
pixels by the orchestrator, then put to BOTH required reader families blind, on
its own crop, as target in1917-cert104-birthplace-decedent. Both read
'Madison Co'. A review is not a vote and was not treated as one - it pointed at
a band, and the band was read.

WHAT IS AND IS NOT CLAIMED. The document names a COUNTY AND NO STATE. Madison
County exists in Indiana and in a dozen other states. Indiana is the obvious
candidate, because the 1900 census household at the centre of C067 is in Monroe
Township, Madison County, Indiana - but that is exactly why it must not be
assumed here: using the disputed document to interpret the undisputed one is how
a circle gets closed. The place is registered as written, and Indiana is named
as an inference and left as one.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
SRC = "deploy/main/media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
REGION = [520, 1900, 1020, 290]

READING = {
    "reading_id": "E0343-birthplace",
    "image": IMG,
    "scale": 4,
    "text_read": "Madison Co",
    "note": (
        "THE DECEDENT'S OWN BIRTHPLACE LINE, which this record did not know the "
        "document carried. AGREED by cowork-opus (r0542_20260918_060202) and "
        "cowork-fable (r0542_20260918_060203), read blind and independently on "
        "18 Sep 2026, one vote each, and compared by tools/agree.py, which "
        "returns AGREE on the whole string - not a word list, the value. "
        "BOTH HEDGES RECORDED VERBATIM, AND THEY ARE DIFFERENT HEDGES: "
        "cowork-opus resolves the word but will not push the middle - 'the i/s "
        "strokes are compressed into a near-continuous wave, so -iso- is "
        "inferred partly from the letter count and the single dot above. I will "
        "not push it further than that.' cowork-fable resolves the middle "
        "cleanly and hedges the end instead - 'the final strokes form a hump "
        "then a long decorative descender loop... I read this as n with a "
        "flourish tail... I mark this final letter as the one uncertain point.' "
        "Neither hedge is on the same letters as the other's, so between them "
        "every letter of the word is resolved by at least one family and no "
        "letter is resolved by neither. "
        "NO STATE IS WRITTEN. The line reads two words and stops. "
        "WHICH FIELD THIS IS RESTS ON LAYOUT, NOT ON READING THE LABEL - the "
        "printed row labels in this block are illegible on this bitonal scan, "
        "as was established for the father and mother rows on 17 Sep and "
        "recorded on E0332. The line sits immediately below the struck-through "
        "occupation entry and immediately above the line reading David Sherry, "
        "which is the NAME OF FATHER row; on this form the row between "
        "occupation and the father's name is BIRTHPLACE OF DECEASED. Both "
        "readers independently describe the clipped line below as a capital-D "
        "word followed by a capital-S word, which is that same David Sherry "
        "line and confirms the position. "
        "NO CONTROL CARD was offered (uncontrolled=true, engine printed "
        "UNCONTROLLED READ); this sheet was measured sheet-wide on 17 Sep as "
        "unable to supply a control-grade single word."),
    "engine_targets": ["in1917-cert104-birthplace-decedent"],
    "readers": ["cowork-opus", "cowork-fable"],
    "uncontrolled": True,
    "hand": "cursive",
    "machine_agreement": "AGREE on the value 'Madison Co' (tools/agree.py, whole-string)",
}

FIX = (
    " *** CORRECTED 18 Sep 2026, ON A BLIND VERIFIER'S FINDING (RV026) AND THEN "
    "ON A BLIND TWO-FAMILY READ. Two lines of this transcription were WRONG and "
    "the error was in the direction that hides evidence: they showed a filled "
    "field as empty. (1) 'DATE OF DEATH (Month) (Day) (Year) ___' IS NOT BLANK - "
    "it reads June 3, 1917, which is what E0340 was already registering FROM "
    "THIS SHEET while this transcription said the field was empty. (2) "
    "'BIRTHPLACE OF DECEASED (State or country) ___' IS NOT BLANK - it reads "
    "'Madison Co', read blind and independently by both required reader families "
    "(reading E0343-birthplace). A COUNTY IS WRITTEN AND NO STATE IS. The "
    "original transcription text is left above rather than rewritten, because it "
    "was cited while it was wrong and whoever goes looking must be able to find "
    "what they were shown. THE GENERAL LESSON: nothing in this project checks a "
    "transcription against the events that cite the same document. A sheet was "
    "simultaneously the source of a date of death and transcribed as having no "
    "date of death, and no gate noticed.")


def main():
    # 1. the reading
    items = json.load(open("record/readings.json", encoding="utf-8"))
    if not any(r.get("reading_id") == READING["reading_id"] for r in items):
        import hashlib
        from PIL import Image
        with Image.open(SRC) as im:
            W, H = im.size
        x, y, w, h = REGION
        rec = dict(READING)
        rec["image_sha256"] = hashlib.sha256(open(SRC, "rb").read()).hexdigest()[:16]
        rec["box_fractional"] = [x / W, y / H, (x + w) / W, (y + h) / H]
        items.append(rec)
        write_atomic("record/readings.json", items)
        print("registered reading", READING["reading_id"])
    else:
        print("reading already present")

    # 2. the source transcription
    doc = json.load(open("record/sources.json", encoding="utf-8"))
    srcs = doc["sources"] if isinstance(doc, dict) and "sources" in doc else doc
    for s in srcs:
        if str(s.get("id", "")).startswith("media/382_1917_death_certificate"):
            if "CORRECTED 18 Sep 2026, ON A BLIND VERIFIER'S FINDING" in (s.get("transcription") or ""):
                print("transcription already corrected")
            else:
                s["transcription"] = (s.get("transcription") or "") + FIX
                print("transcription corrected")
            break
    write_atomic("record/sources.json", doc)

    # 3. the event
    evs = json.load(open("record/events.json", encoding="utf-8"))
    for e in evs:
        if e.get("event_id") != "E0343":
            continue
        e["place"] = "Madison Co. [as written; the document names no state]"
        e["source_ids"] = [IMG]
        e["reading_ids"] = ["E0332-identity", "E0332-physician", "E0343-birthplace"]
        e["engine_targets"] = ["in1917-cert104-identity", "in1917-cert104-physician",
                               "in1917-cert104-birthplace-decedent"]
        e["quote"] = ("FULL NAME: Susan Knotts | DATE OF BIRTH: April 19, 18[5?][1?] | "
                      "AGE: 66 years 3 months 16 days | BIRTHPLACE OF DECEASED: "
                      "Madison Co | DATE OF DEATH: June 3, 1917")
        e["note"] = e["note"].replace(
            "THE BIRTHPLACE IS NOT REGISTERED EITHER. The band read for "
            "E0332-identity does not carry a birthplace field, and the two "
            "census pages that say 'Indiana' are media/381 and media/351 - the "
            "very two documents C067 is about, so neither can be used to place "
            "her birth while the identity question they raise is open.",
            "THE BIRTHPLACE WAS ADDED AFTER THIS EVENT WAS FIRST REGISTERED, AND "
            "THE STORY OF HOW IS THE POINT. This event was registered saying the "
            "certificate carries no birthplace for her. The blind verifier "
            "review that check O demanded (RV026) caught its planted decoy and "
            "then said the sheet's BIRTHPLACE OF DECEASED line is not blank at "
            "all. It was right. The line was put to both required reader "
            "families on its own crop and both read 'Madison Co' (reading "
            "E0343-birthplace). A REVIEW IS NOT A VOTE and was not treated as "
            "one - it pointed at a band and the band was read. "
            "WHAT IS NOT CLAIMED: THE STATE. The document writes a county and "
            "stops. Madison County exists in Indiana, Kentucky, Ohio, Illinois, "
            "New York and elsewhere. INDIANA IS THE OBVIOUS CANDIDATE and is "
            "deliberately NOT registered, because the reason it looks obvious is "
            "the 1900 census household in Monroe Township, MADISON COUNTY, "
            "INDIANA - which is the very document C067 disputes. Using the "
            "disputed page to read the undisputed one is how a circle gets "
            "closed and called a corroboration.")
        e["basis"] += (
            " *** REWORKED 18 Sep 2026 AFTER ITS VERIFIER REVIEW DISAGREED, "
            "which is what the house rule requires - a DISAGREES is reworked, "
            "not argued with. RV026 caught its decoy, confirmed this event's "
            "quote letter for letter and confirmed that reading E0332-identity's "
            "box really contains what it claims, and then found that the "
            "record's transcription of this certificate showed two filled fields "
            "as blank. Both are corrected on the source. One of them, BIRTHPLACE "
            "OF DECEASED, is new evidence about this very person and is now read "
            "and registered.")
        print("reworked E0343")
        break
    write_atomic("record/events.json", evs)


if __name__ == "__main__":
    main()
