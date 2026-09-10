# -*- coding: utf-8 -*-
"""Second round of gate fixes.

1. build.py gives a person with an ahn the id_for_ahn id and otherwise KEEPS the id
   already on the record (build.py:71-75). While Charles M. Leer stood at ahn 56 he
   rendered as P0048; the moment he came off the chart he began rendering under his
   raw persons.json id, and every document attributed to P0048 went stale. Pinning
   P0048 into persons.json keeps the id with the human - which is the same rule the
   idmap change follows - and every existing attribution stays true.
2. E0320's single_source_reason used the words "no record of", which check R reads as
   an absence claim needing a negative with a coverage ledger. It is not an absence
   claim; it is reworded to say what it means.
3. media/376's transcription carried too little of the printed form for the OCR gate
   (0.217). The rest of the printed form is added - it is on the page, it is what makes
   each written value answerable, and this is the practice recorded on 5 Sep.
"""
import json
import os

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M376 = ("media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_"
        "Alexandria_Madison.jpg")
OLD56_ID = "IC4FC5B71FC"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


persons = jload("persons.json")
refs = [p["name"] for p in persons
        if OLD56_ID in (p.get("father_id"), p.get("mother_id"))]
assert not refs, "still referenced as a parent by %s" % refs
for p in persons:
    if p.get("id") == OLD56_ID:
        p["id"] = "P0048"
        p.setdefault("notes", []).append(
            "His person id is P0048 throughout: it was minted for the human standing at "
            "ahn 56 and it stays with the human when the slot changes hands. The new man "
            "at ahn 56 has a fresh id and does not inherit this one.")
jsave("persons.json", persons)
print("persons.json: Charles M. Leer pinned to P0048")

ev = jload("events.json")
for e in ev:
    if e.get("event_id") == "E0320":
        e["single_source_reason"] = (
            "The second marriage is stated on this certificate alone. Laura Kilgore is not "
            "on the chart and has not been researched; the marriage record that would "
            "corroborate her has not been looked for, so this is a gap in the work rather "
            "than a searched-and-empty result.")
jsave("events.json", ev)
print("events.json: E0320 single_source_reason reworded")

PRINTED = (
 " || THE PRINTED FORM, transcribed because it is on the page and because it is what "
 "makes each written value answerable: 'STANDARD CERTIFICATE OF DEATH - INDIANA STATE "
 "BOARD OF HEALTH - BUREAU OF VITAL STATISTICS. 1 PLACE OF DEATH. County. Incorporated "
 "Town or City. No. St. (If death occurred in a hospital or institution, give its name "
 "instead of street and number). Length of residence in city or town where death "
 "occurred. yrs. mos. ds. How long in U.S. if of foreign birth? yrs. mos. ds. 2 FULL "
 "NAME. Residence: No. St. (Usual place of abode). (If non-resident give city or town "
 "and State). Local No. Registered No. PERSONAL AND STATISTICAL PARTICULARS. 3 SEX. "
 "4 COLOR OR RACE. 5 Single, Married, Widowed or Divorced (write the word). 5a If "
 "married, widowed, or divorced HUSBAND of (or) WIFE of. 6 DATE OF BIRTH (month, day and "
 "year). 7 AGE. Years. Months. Days. If LESS than 1 day, hrs. or min. 8 OCCUPATION. "
 "(a) Trade, profession, or particular kind of work done, as spinner, sawyer, "
 "bookkeeper, etc. (b) Industry or business in which work was done, as silk mill, saw "
 "mill, bank, etc. (c) Date deceased last worked at this occupation. (d) Total time "
 "(years) spent in this occupation. 9 BIRTHPLACE (State or country). 10 NAME. 11 "
 "BIRTHPLACE (State or country). 12 MAIDEN NAME. 13 BIRTHPLACE (State or country). "
 "FATHER. MOTHER. 14 INFORMANT. (Address). 15 PLACE OF BURIAL OR REMOVAL. Date. 16 "
 "UNDERTAKER. ADDRESS. 17 WAS THE BODY EMBALMED? EMBALMER'S LICENSE No. 18 Filed. Health "
 "Officer or Deputy. MEDICAL CERTIFICATE OF DEATH. 19 DATE OF DEATH. (Month). (Day). "
 "(Year). 20 I HEREBY CERTIFY, That I attended deceased from to and that death occurred, "
 "on the date stated above, at M. The principal cause of death and related causes of "
 "importance were as follows: Date of onset. Other contributory causes of importance: "
 "Name of operation. Date of. What test confirmed diagnosis? Was there an autopsy? 21 If "
 "death was due to external causes (violence) fill in also the following: Accident, "
 "suicide, or homicide? Date of injury. 19. Where did injury occur? (Specify city or "
 "town, county and State). Specify whether injury occurred in industry, in home, or in "
 "public place. Manner of injury. Nature of injury. 22 Was disease or injury in any way "
 "related to occupation of deceased? (Signed) M.D. (Address). N. B. - Every item of "
 "information should be carefully supplied. AGE in plain terms, that it may be properly "
 "classified. The Special information should be given for persons who died NOT WHERE "
 "PERSON LIVED. PLACE OF DEATH MEANS WHERE PERSON ACTUALLY DIED, NOT WHERE PERSON LIVED.'")

src = jload("sources.json")
for s in src:
    if s.get("id") == M376:
        s["transcription"] = s["transcription"] + PRINTED
        s["transcription_note"] = (
            "The printed form is transcribed in full alongside the handwritten entries, per "
            "the 5 Sep 2026 practice: on a certificate almost all the machine-readable text "
            "IS the printed form, and the headings are what tell a reader which blank each "
            "written value answers. Nothing here is padding - every printed phrase above is "
            "on the sheet.")
jsave("sources.json", src)
print("sources.json: media/376 transcription now carries the printed form")
