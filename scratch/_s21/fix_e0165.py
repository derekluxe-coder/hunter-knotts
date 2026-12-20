#!/usr/bin/env python3
"""Correct E0165, which puts a person one generation ABOVE ahn 48 in a household
where no document the record holds says any such person is there.

WHAT E0165 CLAIMS. Its quote and its note both say that ahn 48's OWN MOTHER,
'P. Knotts', is in the 1900 household - 'a generation above, unnamed beyond an
initial'. That is a claim about slot 97, the mother of ahn 48, and it is the
kind of claim that puts a phantom on a chart: a later session looking for a
cheap closure would find a named woman in the right household with the right
surname and the stated relationship.

WHERE IT COMES FROM. Its own source_ids field is `prose:card-narrative` and its
own read_by says, in writing, that the document was never captured and there is
nothing to magnify. It was never read off a page.

THE DOCUMENT IS HELD. media/351 is that household - Monroe Township, Madison
County, 1900, household 160, head Knott(s) Joseph, wife Susanna. Five people on
five consecutive lines, and the next household begins on the sixth.

WHAT BOTH FAMILIES READ. NEITHER FAMILY READ THE WORD 'MOTHER' IN ANY
RELATIONSHIP CELL. What they read is Head, Wife, [line 3], Son, Daughter. Line 3
is the only relationship cell in dispute: cowork-opus could not resolve it at
all, cowork-fable read 'Daughter[?]'. AND THE NAME ON LINE 3 IS THE 'P.' - both
families read it as a GIVEN NAME, 'Pearl' (cowork-opus 'Pearl N', cowork-fable
'Pearl M'), and a daughter Pearl aged 3 is already on the record in this
couple's 1880 household (E0329). So the 'P. Knotts' of the card narrative is a
daughter, not a grandmother.

WHAT IS NOT CLAIMED. This is NOT registered as a negative and does not close
slot 97. One relationship cell in the five is unresolved by one family, and a
negative in this record is computed from units every strong reader provably
covered, not from five lines one of which would not resolve. What it does is
withdraw an unsupported claim and remove a phantom candidate.

AND IT CORROBORATES A FINDING ALREADY ON THE RECORD. This is the third
independent read to founder on this scan's faintness, on a differently framed
and differently scaled band than the two before it: the personal-description
columns came back almost entirely UNREADABLE from both families, including the
head's own age. That is more evidence for the open route NEXT_SESSION already
names - a native re-capture of this sheet from the holder.
"""
import hashlib
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG = "media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"
SRC = "deploy/main/media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"

READINGS = [
    {
        "reading_id": "E0165-hh160-relations",
        "region": [410, 1860, 790, 330],
        "scale": 4,
        "text_read": ("Five consecutive rows of a household, name then "
                      "relationship to head: (1) Knott[s] Joseph / Head; "
                      "(2) [given name unresolved by one family, Susanna by the "
                      "other] / Wife; (3) Pearl [middle initial N or M] / "
                      "[relationship unresolved by one family, 'Daughter[?]' by "
                      "the other]; (4) [given name unresolved by both] / Son; "
                      "(5) [Hazel or Flossie] / Daughter[?]. The sixth row "
                      "begins the next household with a new surname and Head."),
        "note": (
            "THE READING THAT WITHDRAWS A CLAIM ABOUT SLOT 97. Read blind and "
            "independently by cowork-opus (r0544_20260918_061311) and "
            "cowork-fable (r0545_20260918_061312), one vote each, uncontrolled. "
            "NEITHER FAMILY READ 'MOTHER' IN ANY CELL. "
            "VERBATIM, because the two answers differ and are never averaged: "
            "cowork-opus - 'Row1 Knott Joseph / Head; Row2 [unresolvable given "
            "name] / Wife; Row3 Pearl N / [unresolvable]; Row4 [unresolvable "
            "given name] / Son; Row5 Hazel / Daughter[?]'. cowork-fable - "
            "'1 Knotts Joseph / Head; 2 Susanna / Wife; 3 Pearl M / Daughter[?]; "
            "4 [too faint, Amos or Emma] / Son; 5 Flossie / Daughter[?]; "
            "(6 partial: Marble Thomas / Head)'. "
            "WHAT BOTH RESOLVE: the surname and given name on row 1 and the word "
            "Head; the word Wife on row 2; the given name Pearl on row 3; the "
            "word Son on row 4; a hedged Daughter on row 5. "
            "WHAT NEITHER RESOLVES: the given name on row 4 - so GROVER, whom the "
            "card narrative places in this household, is NOT confirmed by this "
            "read. The two families also DISAGREE on row 5's given name, Hazel "
            "against Flossie, and that disagreement is recorded and not resolved. "
            "THE CONCLUSION THIS SUPPORTS AND ITS LIMIT: no cell here says "
            "Mother, and the only 'P.' in the household is a given name on a row "
            "that one family reads as a daughter. That is enough to WITHDRAW the "
            "claim that a mother is present. It is NOT enough to register a "
            "negative, because one of the five relationship cells did not resolve "
            "for one family."),
    },
    {
        "reading_id": "E0165-hh160-personal",
        "region": [1080, 1860, 510, 330],
        "scale": 5,
        "text_read": ("Colour, sex, month and year of birth, age, marital status "
                      "and years married for the same five rows: ALMOST ENTIRELY "
                      "UNREADABLE. Nothing from this band is claimed."),
        "note": (
            "A FAILED READ, REGISTERED BECAUSE THE FAILURE IS THE FINDING. Read "
            "blind by cowork-opus (r0544_20260918_061312) and cowork-fable "
            "(r0544_20260918_061313) at 5x, one vote each, uncontrolled. Both "
            "returned CONFIDENCE: low and both marked most cells UNREADABLE. "
            "cowork-opus verbatim: 'row 1: W / M / F-b[?] / 18-- / UNREADABLE / M "
            "/ 2[?]; row 2: UNREADABLE / F / UNREADABLE / 1--- / UNREADABLE / "
            "UNREADABLE / UNREADABLE; ... row 5: all UNREADABLE'. cowork-fable "
            "verbatim: 'R1 W[?] M Feb[?] 18?? 57[?] M 28; R2 ? F ? 18?? ? M[?] ?; "
            "R3 ? F Dec[?] 188? 2? S -; R4 W[?] M Jan[?] 18?? ? ? -; R5 ? F[?] "
            "Dec[?] 18?? 8[?] S -'. "
            "NOT ESTABLISHED, AND EACH MATTERS: the HEAD'S AGE (one family offers "
            "57[?], the other cannot read it; the record's card narrative says "
            "59); the WIFE'S BIRTH MONTH AND YEAR, which is the whole substance "
            "of C067 - one family reads '18??' and the other '1---', so this scan "
            "still does not deliver April 1842 or anything else; and the "
            "daughter's birth date, where one family offers 188? and the other "
            "nothing. "
            "THIS IS THE THIRD INDEPENDENT READ TO FOUNDER ON THIS SCAN, on a "
            "band framed and scaled differently from the two before it. The open "
            "route is unchanged and now better evidenced: a native re-capture of "
            "this sheet from the holder, exactly as media/384 was re-captured "
            "from media/321."),
    },
]

ADDENDUM = (
    " *** CORRECTED 18 Sep 2026. THE CLAIM THAT HIS OWN MOTHER IS IN THIS "
    "HOUSEHOLD IS WITHDRAWN. It was never read from a document - this event's "
    "own source_ids field says `prose:card-narrative` and its own read_by says "
    "the document was never captured. THE DOCUMENT IS HELD: media/351 is this "
    "household, and both required reader families have now read its five "
    "relationship cells blind (reading E0165-hh160-relations). NEITHER FAMILY "
    "READ THE WORD 'MOTHER' ANYWHERE. What they read is Head, Wife, an "
    "unresolved cell that one family reads 'Daughter[?]', Son, and Daughter. "
    "AND THE 'P.' IS A GIVEN NAME: both families read row 3's name as PEARL "
    "(one 'Pearl N', the other 'Pearl M'), and a daughter Pearl aged 3 is "
    "already on this couple's 1880 household, E0329. The card narrative turned "
    "a daughter into a grandmother. "
    "WHY THIS MATTERED ENOUGH TO CHASE: the withdrawn sentence is a claim about "
    "SLOT 97, the mother of this man, and it named her. A session hunting a "
    "cheap closure would have found a woman of the right surname in the right "
    "household with the relationship apparently stated, and put a person on the "
    "chart who is not there. "
    "WHAT IS NOT CLAIMED: this does not close slot 97 and is not registered as "
    "a negative. One of the five relationship cells did not resolve for one "
    "family, and a negative here is computed from units every strong reader "
    "provably covered. "
    "ALSO NOT CONFIRMED BY THAT READ: the child GROVER, whose given name neither "
    "family could resolve, and the head's stated AGE OF 59, which the "
    "personal-description band would not deliver to either family (reading "
    "E0165-hh160-personal). The township, county, year, the head's name and the "
    "word Wife are what tie this event to this image.")


def main():
    items = json.load(open("record/readings.json", encoding="utf-8"))
    have = {str(r.get("reading_id")) for r in items}
    from PIL import Image
    with Image.open(SRC) as im:
        W, H = im.size
    sha = hashlib.sha256(open(SRC, "rb").read()).hexdigest()[:16]
    for spec in READINGS:
        if spec["reading_id"] in have:
            print("SKIP", spec["reading_id"]); continue
        x, y, w, h = spec["region"]
        items.append({
            "reading_id": spec["reading_id"],
            "image": IMG,
            "image_sha256": sha,
            "box_fractional": [x / W, y / H, (x + w) / W, (y + h) / H],
            "scale": spec["scale"],
            "text_read": spec["text_read"],
            "note": spec["note"],
            "engine_targets": ["kn1900-hh160-relations" if "relations" in spec["reading_id"]
                               else "kn1900-hh160-personal"],
            "readers": ["cowork-opus", "cowork-fable"],
            "uncontrolled": True,
            "hand": "handwritten",
            "machine_agreement": ("tools/agree.py per field; the cells both "
                                  "families resolve and the cells neither "
                                  "resolves are listed separately in the note"),
        })
        print("registered", spec["reading_id"])
    write_atomic("record/readings.json", items)

    evs = json.load(open("record/events.json", encoding="utf-8"))
    for e in evs:
        if e.get("event_id") != "E0165":
            continue
        if "THE CLAIM THAT HIS OWN MOTHER IS IN THIS HOUSEHOLD IS WITHDRAWN" in e.get("note", ""):
            print("E0165 already corrected"); break
        e["note"] = e["note"] + ADDENDUM
        e["quote"] = ("head, age 59 (b. ~1841), born Indiana, wife Susanna, "
                      "[WITHDRAWN 18 Sep 2026: 'his own mother (P. Knotts) in "
                      "the household' - see the note; the row in question reads "
                      "the given name Pearl to both reader families], children "
                      "incl. Grover and Flossie")
        e["reading_ids"] = ["E0165-hh160-relations", "E0165-hh160-personal"]
        e["engine_targets"] = ["kn1900-hh160-relations", "kn1900-hh160-personal"]
        if IMG not in e.get("source_ids", []):
            e["source_ids"] = [IMG] + list(e.get("source_ids", []))
        print("corrected E0165")
        break
    write_atomic("record/events.json", evs)


if __name__ == "__main__":
    main()
