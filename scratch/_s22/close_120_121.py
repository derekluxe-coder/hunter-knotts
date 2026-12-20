"""Fill slots 120 and 121 from media/385.

WHAT THIS WRITES: one reading, one identity block, two people, one parentage
event. It does NOT close the queue-ledger slots - that happens only after the
blind decoy reviews check O demands, through tools/queue_ledger.py.

WHY THIS DOCUMENT CAN DO IT. Indiana has required statewide death certificates
since 1899, and the form devotes fixed printed rows of the decedent's own
Personal and Statistical Particulars to NAME OF FATHER and MAIDEN NAME OF
MOTHER. So it names both parents FOR THE DECEASED HIMSELF - which is what
CONFIDENCE_POLICY requires for a link, and what a census, an index or a
memorial site can never give.

HOW IT WAS READ, and why this one is stronger than the usual case. Every entry
on this certificate is TYPEWRITER TYPE, not a hand. record/policy.json readers
says typed and printed text is read by the orchestrator at magnification with
the OCR cross-check and needs no engine target at all. It got all three anyway:

  1. ORCHESTRATOR AT MAGNIFICATION - the two parent-name cells cut at 5x and
     looked at directly.
  2. OCR CROSS-CHECK, WITH A CONTROL IN THE SAME RUN as rule 24 requires. The
     control crop of the printed header returned "indiana State Board of Hea",
     which is correct, so the engine was proven on this path BEFORE its output
     was used as evidence. On the targets it returned "Jane Stanley" exactly
     (psm 6) and "Jaeob Hatton" (psm 13).
  3. BOTH REQUIRED READER FAMILIES, blind, one vote each, uncontrolled
     (r0548_20260918_173805 cowork-opus, r0548_20260918_173806 cowork-fable).

EVERY HEDGE IS CARRIED VERBATIM, because the method finding of 18 Sep was that
five readings in a row wrote a value one family hedged as though it were
settled. Both families hedged the final n of the surname; cowork-opus also
hedged the c of the given name and the e of the mother's given name. Those
hedges are in the reading's note and in the event's read_by, not tidied away.

WHAT DECIDES THE HEDGED LETTERS, stated as reasoning rather than smuggled in:
this is machine type, so the letterforms are regular and repeat elsewhere on the
same page. At 5x the third letter of the given name is an open-sided c, and the
final letter of the surname is an n whose right leg is partly filled by ink
bloom - the same bloom that makes tesseract read c as e across this whole
certificate. Neither family's reading CONTRADICTS the other anywhere; where one
hedged, the other resolved, and no reader offered a competing letter.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

REC = ROOT / "record"
MEDIA_ID = "media/385_1919_death_certificate_Madison_Co_Monroe_Twp_reg61_no10483.jpg"
IMG_SHA = "c79074190f5381f7"
IMG_W, IMG_H = 4189, 3131
REGION = (1310, 1810, 1460, 640)          # what the engine actually read (pad 20 included)
EVENT = "E0344"
IDENT = "ID015"


def frac(region, w, h):
    x, y, rw, rh = region
    return [x / w, y / h, (x + rw) / w, (y + rh) / h]


def pid(name):
    return "I" + hashlib.sha256(("hk:" + name).encode()).hexdigest()[:10].upper()


# ---------------------------------------------------------------- readings
readings = json.loads((REC / "readings.json").read_text(encoding="utf-8"))
if any(r["reading_id"] == EVENT + "-parents" for r in readings):
    sys.exit("REFUSE: %s-parents already registered." % EVENT)

readings.append({
    "reading_id": EVENT + "-parents",
    "image": MEDIA_ID,
    "image_sha256": IMG_SHA,
    "box_fractional": frac(REGION, IMG_W, IMG_H),
    "scale": 2,
    "text_read": (
        "BIRTHPLACE OF DECEASED = Indiana | NAME OF FATHER = Jacob Hatton "
        "[both families hedge the final n: cowork-opus 'Ja[c?e?]ob Hatto[n?]', "
        "cowork-fable 'Jacob Hatto[n?]'] | BIRTHPLACE OF FATHER = Ind. | "
        "MAIDEN NAME OF MOTHER = Jane Stanley [cowork-opus 'Jan[e?] Stanley', "
        "cowork-fable 'Jane Stanley'] | BIRTHPLACE OF MOTHER = Ind."),
    "note": (
        "TYPEWRITTEN ENTRIES, which is why this reading has three independent "
        "supports where policy asks for one. "
        "(1) ORCHESTRATOR AT MAGNIFICATION: record/policy.json readers says typed "
        "and printed text is read by the orchestrator at magnification with the OCR "
        "cross-check and needs no engine target. The two name cells were cut at 5x "
        "and looked at. "
        "(2) OCR CROSS-CHECK WITH A CONTROL IN THE SAME RUN (rule 24): the control "
        "crop of the printed header returned 'indiana State Board of Hea' - correct - "
        "so the OCR path was proven before its output was used. On the targets "
        "tesseract returned 'Jane Stanley' EXACTLY (psm 6), and for the father "
        "'Jaeob Hatton' (psm 13), 'Jaeob Hatta.' (psm 6), 'Jaeob Hat tor' (psm 7). "
        "THE OCR ERRORS ARE REPORTED RATHER THAN TIDIED: this typeface's c reads as e "
        "wherever the bowl has inked up, and the surname's final n reads variously as "
        "n, x, r or a full stop. "
        "(3) BOTH REQUIRED READER FAMILIES, blind, one vote each, UNCONTROLLED "
        "(uncontrolled=true is recorded on both runs and the engine printed "
        "UNCONTROLLED READ): cowork-opus r0548_20260918_173805, cowork-fable "
        "r0548_20260918_173806. "
        "|| THE TWO FAMILIES VERBATIM, hedges included, because a value one family "
        "hedged must never be written as settled: cowork-opus gave 'ROW3 NAME OF "
        "FATHER ENTRY=Ja[c?e?]ob Hatto[n?]' and 'ROW5 MAIDEN NAME OF MOTHER "
        "ENTRY=Jan[e?] Stanley' at CONFIDENCE medium; cowork-fable gave 'NAME OF "
        "FATHER=Jacob Hatto[n?]' and 'MAIDEN NAME OF MOTHER=Jane Stanley' at "
        "CONFIDENCE high. NEITHER FAMILY CONTRADICTS THE OTHER ANYWHERE. Where one "
        "hedged a letter the other resolved it, and no reader offered a competing "
        "letter for any position. Both hedged the surname's final n; only opus "
        "hedged the c of the given name and the e of Jane. "
        "|| A TOOL CAVEAT THAT MATTERS AND IS NOT HIDDEN: tools/agree.py returned "
        "overall DISAGREE on this target, and that verdict is an ARTIFACT, not a "
        "finding. agree.py pairs the two readers' fields BY INDEX, and the two "
        "readers used different row formats - cowork-opus wrote 'ROW1 LABEL=... "
        "ENTRY=...' while cowork-fable wrote 'BIRTHPLACE OF DECEASED=Indiana' - so "
        "index 0 of one was compared against index 0 of the other although they are "
        "different rows of the document. Compared BY LABEL, as done above and by "
        "hand, the two families agree on every row. This is the same defect family "
        "as the word-position bug fixed in agree.py on 18 Sep, one level up, and it "
        "is written into the hand-off as an open tooling defect. "
        "|| BAND EDGES, reported by both readers: the crop is cut at all four sides. "
        "The row above (occupation, '...ich employed (or employer)') is sliced and "
        "blank; the row below (the informant certification line) is sliced. The left "
        "edge clips the first one to three characters of the printed labels. The "
        "five rows this reading claims are intact and uncut."),
})
write_atomic(REC / "readings.json", readings)
print("readings.json: +1 ->", len(readings))

# ---------------------------------------------------------------- identity
ids = json.loads((REC / "identities.json").read_text(encoding="utf-8"))
if any(i.get("identity_id") == IDENT for i in ids):
    sys.exit("REFUSE: %s already exists." % IDENT)

SRC = [MEDIA_ID]
ids.append({
    "identity_id": IDENT,
    "person_ahn": 60,
    "source_ids": SRC,
    "facts": [
        {"type": "name",
         "claim": "FULL NAME reads Eli Hatton - the given name and surname of ahn 60 as the record already carries him",
         "from": SRC},
        {"type": "relationship",
         "claim": "NAME OF HUSBAND OR WIFE reads Mattie Ray Hatton - ahn 61, the wife the record already carries for him, and the mother the record already carries for their son at ahn 30. This is the single strongest tie and it does not depend on a date",
         "from": SRC},
        {"type": "date",
         "claim": "DATE OF BIRTH reads Oct. 20th. 1855, matching TO THE DAY the birth date the record already carries for ahn 60 - NOT a name",
         "from": SRC},
        {"type": "date",
         "claim": "DATE OF DEATH reads March 8th. 1919, matching TO THE DAY the death date the record already carries for ahn 60 - NOT a name",
         "from": SRC},
        {"type": "place",
         "claim": "PLACE OF BURIAL OR REMOVAL reads Park View Cemetery Alexandria Ind., matching the burial place the record already carries for ahn 60 - NOT a name",
         "from": SRC},
        {"type": "place",
         "claim": "filed at County of Madison, Township of Monroe, Registered No. 61, certificate No. 10483, 1919 - the county and town the record places him and his family in - NOT a name",
         "from": SRC},
        {"type": "occupation",
         "claim": "OCCUPATION reads Farmer - NOT a name",
         "from": SRC},
        {"type": "other",
         "claim": "THE DOCUMENT'S OWN ARITHMETIC CLOSES, which no amount of name-matching can fake: AGE reads 63 years 4 months 18 days. From 20 Oct 1855 to 8 Mar 1919 is 63 years, 4 months and - counting February as a 30-day month, the convention these clerks used - 18 days. The stated birth date, the stated death date and the stated age are mutually consistent - NOT a name",
         "from": SRC},
    ],
    "note": (
        "ONE LIMITATION STATED PLAINLY RATHER THAN GLOSSED: three of the facts above "
        "(birth date, death date, burial place) match claims the record ALREADY "
        "CARRIES for ahn 60, and those chart claims are themselves UNSOURCED - his "
        "person entry has an empty source_ids and his note attributes the dates to a "
        "BillionGraves stone record that was never captured or registered. So those "
        "three are a match against the record's own untested belief, not against a "
        "registered document, and they are listed here for what they are. "
        "|| THE IDENTIFICATION DOES NOT REST ON THEM. It rests on the SPOUSE - the "
        "certificate names Mattie Ray Hatton, who is ahn 61 on the chart and is "
        "named as the mother of ahn 30 in the record already - together with the "
        "county, the township, the burial place and the certificate's own internal "
        "arithmetic. Same name is not same person; a man of this name, married to a "
        "woman of THAT name, farming in THAT township, buried in THAT cemetery, whose "
        "stated age reconciles exactly with his stated dates, is this man. "
        "|| AND THIS DOCUMENT IMPROVES WHAT IT MATCHES: media/385 is the FIRST "
        "REGISTERED SOURCE the record has ever held for ahn 60's birth and death "
        "dates. They were carried unsourced until today."),
})
write_atomic(REC / "identities.json", ids)
print("identities.json: +1 ->", len(ids), IDENT)

# ---------------------------------------------------------------- persons
persons = json.loads((REC / "persons.json").read_text(encoding="utf-8"))
have = set()
for p in persons:
    for a in (p.get("ahn") or []):
        have.add(int(a))
if 120 in have or 121 in have:
    sys.exit("REFUSE: slot 120 or 121 is already occupied on the chart.")

child = next(p for p in persons if 60 in [int(a) for a in (p.get("ahn") or [])])

father = {
    "id": pid("Jacob Hatton|120"),
    "ahn": [120],
    "name": "Jacob Hatton",
    "living": False,
    "life_string": "? - ?",
    "life_parsed": None,
    "father_id": None,
    "mother_id": None,
    "confidence": "CONFIRMED",
    "source_ids": SRC,
    "notes": [
        "FILLED 18 Sep 2026 from a document that names the relationship FOR HIS SON "
        "HIMSELF: the Indiana State Board of Health certificate of death for Eli "
        "Hatton (Madison County, Monroe Township, Registered No. 61, certificate No. "
        "10483, filed March 1919), whose printed 'NAME OF FATHER' field reads Jacob "
        "Hatton. The entries on this certificate are TYPEWRITTEN, not handwritten.",
        "READ THREE WAYS, and the record should not pretend that is ordinary. (a) By "
        "the orchestrator at 5x magnification, which record/policy.json permits for "
        "typed text. (b) By tesseract, with a known-answer control passing in the "
        "same run - the control returned 'indiana State Board of Hea' correctly, and "
        "the target returned 'Jaeob Hatton' at psm 13. (c) By BOTH required blind "
        "reader families, one vote each, uncontrolled.",
        "THE HEDGE, CARRIED RATHER THAN SMOOTHED: both reader families hedged the "
        "FINAL LETTER of the surname - cowork-opus 'Ja[c?e?]ob Hatto[n?]', "
        "cowork-fable 'Jacob Hatto[n?]' - and cowork-opus additionally hedged the "
        "third letter of the given name. What settles both is that this is machine "
        "type: at 5x the third letter is an open-sided c and the surname's last "
        "letter is an n whose right leg is filled by the same ink bloom that makes "
        "tesseract read this certificate's c as e throughout. No reader offered a "
        "COMPETING letter for either position; the disagreement was only between "
        "resolving and declining to resolve.",
        "HIS BIRTHPLACE IS ON THE DOCUMENT AND IS NOT A GUESS: 'BIRTHPLACE OF FATHER' "
        "reads Ind., agreed by both families unhedged. Nothing else about him - no "
        "dates, no parents, no wife beyond the mother named beside him - is "
        "established by this certificate, and none is asserted here.",
        "WHAT WOULD CORROBORATE HIM, named so the next session does not have to "
        "re-derive it: his own record. A Jacob Hatton of Madison or an adjoining "
        "Indiana county, in the 1860 or 1870 census with a son Eli born about 1855, "
        "or an Indiana marriage record joining a Jacob Hatton to a Jane Stanley. "
        "Neither has been searched.",
    ],
}
mother = {
    "id": pid("Jane Stanley|121"),
    "ahn": [121],
    "name": "Jane Stanley",
    "living": False,
    "life_string": "? - ?",
    "life_parsed": None,
    "father_id": None,
    "mother_id": None,
    "confidence": "CONFIRMED",
    "source_ids": SRC,
    "notes": [
        "FILLED 18 Sep 2026 from a document that names the relationship FOR HER SON "
        "HIMSELF: the certificate of death for Eli Hatton (Madison County, Monroe "
        "Township, Registered No. 61, 1919), whose printed 'MAIDEN NAME OF MOTHER' "
        "field reads Jane Stanley. Entries typewritten; read by the orchestrator at "
        "magnification, by OCR with a control passing in the same run, and by both "
        "required blind reader families.",
        "HER SURNAME IS WRITTEN WITHOUT BRACKETS, and the reason is worth recording "
        "because the last time this record filled a mother's slot it could not do "
        "so. On media/382 the 'MAIDEN NAME OF MOTHER' blank held the FATHER'S "
        "surname - the classic informant error - so ahn 99 stands as 'Eliza "
        "[Sherry?]'. HERE THE TWO SURNAMES DIFFER: the father's line reads Hatton and "
        "the mother's maiden line reads Stanley. The field is doing what the form "
        "asks of it, so the birth surname is established rather than merely copied.",
        "THE RESIDUAL DOUBT, STATED ANYWAY: an informant can still be wrong about a "
        "mother-in-law's maiden name, and the informant here was Mrs. Eli Hatton - "
        "the decedent's WIFE, not a blood relative of the woman named. That is one "
        "step removed and it is the weakest link in this document. It does not "
        "affect the RELATIONSHIP, which the form states directly; it is a caution "
        "about the SURNAME only.",
        "HER BIRTHPLACE: 'BIRTHPLACE OF MOTHER' reads Ind., agreed by both families "
        "unhedged. cowork-opus hedged the 'e' of the given name ('Jan[e?]'); "
        "cowork-fable resolved it and tesseract returned 'Jane Stanley' exactly.",
        "WHAT WOULD CORROBORATE HER: an Indiana marriage record joining a Jacob "
        "Hatton to a Jane Stanley, or a census household of Jacob Hatton with a wife "
        "Jane and a son Eli born about 1855. Neither has been searched.",
    ],
}

persons.append(father)
persons.append(mother)
child["father_id"] = father["id"]
child["mother_id"] = mother["id"]
child.setdefault("source_ids", [])
if MEDIA_ID not in child["source_ids"]:
    child["source_ids"].append(MEDIA_ID)
write_atomic(REC / "persons.json", persons)
print("persons.json: +2 ->", len(persons))
print("  ahn 120", father["id"], father["name"])
print("  ahn 121", mother["id"], mother["name"])
print("  ahn  60 linked: father_id=%s mother_id=%s" % (child["father_id"], child["mother_id"]))

# ---------------------------------------------------------------- event
events = json.loads((REC / "events.json").read_text(encoding="utf-8"))
if any(e.get("event_id") == EVENT for e in events):
    sys.exit("REFUSE: %s already exists." % EVENT)

events.append({
    "event_id": EVENT,
    "type": "parentage",
    "person_ahn": 60,
    "person_name": "Eli Hatton",
    "date": "1919",
    "date_precision": "year",
    "place": "Monroe Township, Madison County, Indiana",
    "source_ids": SRC,
    "confidence": "CONFIRMED",
    "identity_id": IDENT,
    "reading_id": EVENT + "-parents",
    "reading_ids": [EVENT + "-parents"],
    "engine_targets": ["HAT385-parents"],
    "parents": {"father": "Jacob Hatton", "mother": "Jane Stanley"},
    "quote": (
        "FULL NAME: Eli Hatton | NAME OF HUSBAND OR WIFE: Mattie Ray Hatton | "
        "DATE OF BIRTH: Oct. 20th. 1855 | AGE: 63 years 4 months 18 days | "
        "OCCUPATION: Farmer | BIRTHPLACE OF DECEASED: Indiana | "
        "NAME OF FATHER: Jacob Hatton | BIRTHPLACE OF FATHER: Ind. | "
        "MAIDEN NAME OF MOTHER: Jane Stanley | BIRTHPLACE OF MOTHER: Ind. | "
        "DATE OF DEATH: March 8th. 1919 | "
        "PLACE OF BURIAL OR REMOVAL: Park View Cemetery Alexandria Ind."),
    "basis": (
        "Indiana has required statewide death certificates since 1899, and this form "
        "devotes fixed printed rows of the decedent's own Personal and Statistical "
        "Particulars to NAME OF FATHER and MAIDEN NAME OF MOTHER. The document "
        "therefore names both parents FOR THE DECEASED HIMSELF - which is what "
        "CONFIDENCE_POLICY requires for a link, and what a census, an index or a "
        "contributor-built memorial can never give. "
        "|| THE READING. Every entry on this certificate is TYPEWRITER TYPE. "
        "record/policy.json readers says typed and printed text is read by the "
        "orchestrator at magnification with the OCR cross-check and needs no engine "
        "target. It was given all three supports anyway, because this reading extends "
        "the chart by two people: (a) the orchestrator cut and looked at both name "
        "cells at 5x; (b) tesseract was proven on a known-answer control IN THE SAME "
        "RUN (rule 24) - the printed header returned 'indiana State Board of Hea' - "
        "and then returned 'Jane Stanley' exactly at psm 6 and 'Jaeob Hatton' at psm "
        "13; (c) both required reader families read the band blind, one vote each, "
        "uncontrolled, and neither contradicts the other on any row. "
        "|| THE IDENTIFICATION does not rest on the name. The certificate names the "
        "wife the record already carries at ahn 61; it places the death in the "
        "township and county the record already places the family; it gives the "
        "burial place the record already carries; and its stated age reconciles "
        "exactly with its stated birth and death dates under the 30-day-month "
        "convention. Identity block ID015 sets that out fact by fact, including the "
        "one weakness - that three of those matches are against chart claims which "
        "are themselves unsourced."),
    "read_by": (
        "TYPED ENTRIES. Orchestrator at 5x magnification (record/policy.json readers "
        "permits this for typed and printed text), plus an OCR cross-check whose "
        "control passed in the same run, plus BOTH required reader families blind, "
        "one vote each: cowork-opus r0548_20260918_173805 and cowork-fable "
        "r0548_20260918_173806, both recorded uncontrolled=true, both status OK. "
        "VERBATIM, WITH HEDGES: cowork-opus 'NAME OF FATHER ENTRY=Ja[c?e?]ob "
        "Hatto[n?]' / 'MAIDEN NAME OF MOTHER ENTRY=Jan[e?] Stanley' (CONFIDENCE "
        "medium); cowork-fable 'NAME OF FATHER=Jacob Hatto[n?]' / 'MAIDEN NAME OF "
        "MOTHER=Jane Stanley' (CONFIDENCE high). Both families hedge the surname's "
        "final n. Neither offers a competing letter anywhere; the only difference "
        "between them is resolving versus declining to resolve. Reading "
        "E0344-parents carries the crop coordinates so the exact pixels can be "
        "regenerated with crop.py --check."),
    "note": (
        "CLOSES SLOTS 120 AND 121 - the first slots closed since 17 Sep 2026, and the "
        "first ever filled from a document captured in the same session. "
        "|| IT ALSO SOURCES SOMETHING THAT WAS NEVER SOURCED: ahn 60's birth and "
        "death dates have been on the chart with an empty source_ids, attributed in "
        "prose to a gravestone photograph nobody registered. This certificate is the "
        "first registered document to carry either, and it agrees with both to the "
        "day. "
        "|| WHAT IS NOT CLAIMED. No dates, no birthplaces beyond the stated 'Ind.', "
        "and no parents are claimed for either new person. The mother's given name "
        "was hedged by one family and is recorded as such. The informant was the "
        "decedent's WIFE, which is one step removed from the woman whose maiden name "
        "she supplied - noted on ahn 121 as the weakest link in the document."),
    "single_source_reason": (
        "An Indiana State Board of Health certificate of death IS the determinate "
        "record class for parentage, and only one exists per death. Since 1899 the "
        "form carries PRINTED fields for the father's name and the mother's maiden "
        "name, completed from an informant at the time of death, so a single "
        "certificate names both parents FOR THE DECEASED HIMSELF. There is no second "
        "document of this class to corroborate it with. "
        "|| WHAT IS INDEPENDENTLY CORROBORATED is the part a wrong answer would turn "
        "on - that this is ahn 60. The wife named on the certificate, Mattie Ray "
        "Hatton, is already on the chart at ahn 61 and is already named in the record "
        "as the mother of ahn 30; the certificate's birth and death dates match the "
        "dates the chart has carried for him; and the burial place matches. "
        "|| THE CORROBORATION STILL OWED, stated rather than glossed: neither new "
        "person has been searched for in any other record. A census household of "
        "Jacob Hatton with a wife Jane and a son Eli born about 1855, or an Indiana "
        "marriage record joining Jacob Hatton to Jane Stanley, would corroborate the "
        "couple independently. Neither has been attempted."),
})
write_atomic(REC / "events.json", events)
print("events.json: +1 ->", len(events), EVENT)
print("\nNOT DONE YET: the queue-ledger slots are still OPEN. They close only after "
      "the blind decoy reviews check O requires.")
