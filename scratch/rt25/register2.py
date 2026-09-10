# -*- coding: utf-8 -*-
"""RT0025 part 2 - source, readings, events and conflicts for media 378."""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
sys.path.insert(0, os.path.join(WS, "scratch", "rt25"))
REC = os.path.join(WS, "record")
import crop
import look
from register import M378, SRCFILE, CAPTURED, READINGS, W, H, add_media

M321 = "media/321_Word_Mattie_Elyza_1922_Indiana_death_certificate_35934.jpg"
M355 = "media/355_Fairview_register_SIGS_vol3_p59_Moore_Harriet_1889.jpg"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


CAP = (
 "CAPTURED 10 Sep 2026 16:04 ET at native resolution (research browser, tile capture, "
 "scratch/rt25/cap.py; 3768x2871) from Ancestry collection 60716 'Indiana, U.S., Death "
 "Certificates, 1899-2017', image 45232_356132-01168, record 9375 - under route RT0025, "
 "written 10 Sep 2026 16:01:27 ET, BEFORE the record was opened (check P). "
 "INDIANA STATE BOARD OF HEALTH, CERTIFICATE OF DEATH, registered no. 3536, page 284: "
 "HENRY O. MOORE of 1923 Rear Market Street, New Albany, Floyd County; male, white, "
 "married, husband of Almelia Moore; born 14 March 1852 INDIANA; aged 55 years 1 month 10 "
 "days; occupation LABORER; NAME OF FATHER JAMES MOORE, BIRTHPLACE OF FATHER IRELAND; "
 "MAIDEN NAME OF MOTHER HARRIETT B[URRA/ARRASS]..L[Y], BIRTHPLACE OF MOTHER NEW YORK; "
 "informant Amelia Moore of New Albany; died 24 April 1907 of carcinoma of the stomach "
 "(Dr. D. F. Davis); buried FAIRVIEW, New Albany, 26 April 1907; undertaker Lottich Bros. "
 "WHY THIS RECORD WAS SOUGHT: the Fairview burial register (image 355) records HARRIET "
 "MOORE, ahn 43, buried 24 July 1889 in a lot owned by HENRY O. MOORE, and the record has "
 "carried him since as the lead into that family. He was her son. Six regions were put "
 "BLIND to cowork-opus AND cowork-fable with three same-hand single-word controls each "
 "(Male, White, Married, Laborer), cut by hand and proved by eye after a first pass "
 "clipped the final letter of every one of them; the injected commit window was checked "
 "for every answer before dispatch and contained none of them, so these reads are blind "
 "in fact and not only in form. Five of the six targets had both votes in at "
 "registration; the sixth (the father's name line) is named in the readings as owed.")

SRC = {
 "id": M378, "image": M378, "thumb": "mediacat/378_t.jpg", "on_server": True,
 "route_id": "RT0025", "captured": CAPTURED, "caption": CAP,
 "repository": ("Indiana Archives and Records Administration, Indianapolis; Indiana State "
   "Board of Health death certificates, year 1907 roll 04; via Ancestry.com collection "
   "60716, record 9375, image 45232_356132-01168"),
 "citation": ("Indiana State Board of Health, Certificate of Death, registered no. 3536 "
   "(1907), Henry O. Moore, New Albany, Floyd County, Indiana; Indiana Archives and "
   "Records Administration; Ancestry collection 60716, record 9375; captured 10 Sep 2026 "
   "after the route line was written."),
 "transcription": (
   "PLACE OF DEATH  County of Floyd  Township of New Albany  or Town of ___  or City of "
   "New Albany  1923 Rear Market St.  Ward 1 | FULL NAME Henry [A/C/O]. Moore | PERSONAL "
   "AND STATISTICAL PARTICULARS - SEX Male | COLOR White | DATE OF BIRTH Mar (Month) 14 "
   "(Day) 185[1/2] (Year) | AGE 55 years, 1 months, 10 days | SINGLE, MARRIED, WIDOWED, OR "
   "DIVORCED Married | NAME OF HUSBAND OR WIFE Almelia Moore | BIRTHPLACE (State or "
   "Country) Indiana | NAME OF FATHER James Moore | BIRTHPLACE OF FATHER (State or "
   "Country) Ireland | MAIDEN NAME OF MOTHER Harriett B[urra/arrass]..l[y] | BIRTHPLACE "
   "OF MOTHER (State or Country) New York | OCCUPATION Laborer | THE ABOVE STATED PERSONAL "
   "PARTICULARS ARE TRUE TO THE BEST OF MY KNOWLEDGE AND BELIEF (Informant) Amelia Moore "
   "(Address) New Albany | Filed Apr. 26 1907 Chester C. Funk, Health Officer or Deputy | "
   "MEDICAL CERTIFICATE OF DEATH - DATE OF DEATH 4 (Month) 24 (Day) 1907 (Year) | I HEREBY "
   "CERTIFY, That I attended deceased from Mch 1 1907 to 4-24 1907, that I last saw h[im] "
   "alive on Mch 24 1907, and that death occurred on the date stated above, at 9:30 P.M. "
   "The IMMEDIATE CAUSE OF DEATH was as follows: Carcinoma of Stomach (duration) - days. "
   "Contributory Gastric Ulcer (duration) - days | (Signed) D. F. Davis, M.D. 4-25 1907 "
   "(Address) New Albany | PLACE OF BURIAL OR REMOVAL Fairview N.A.  DATE OF BURIAL April "
   "26 1907 | UNDERTAKER Lottich Bros  ADDRESS New Albany | Registered No. 3536 | 284.  "
   "[The printed headings are transcribed with the handwriting because they are on the "
   "page and are what tells a reader which blank each written value answers. The medical "
   "half, the informant, the undertaker and the burial line are the orchestrator's read at "
   "magnification, not engine readings, and are marked so.]"),
 "transcription_note": ("Printed form headings are transcribed together with the "
   "handwritten entries, per the 5 Sep 2026 practice: on a certificate almost all the "
   "machine-readable text IS the printed form."),
 "people": [{"id": "P0042", "basis": "named as the father of the deceased"},
            {"id": "P0043", "basis": "named as the mother of the deceased"}],
}

EVENTS = [
 {"event_id": "E0324", "type": "attribute", "person_ahn": 42,
  "person_name": "James W. Moore", "date": "1907-04-24", "date_precision": "day",
  "place": "New Albany, Floyd County, Indiana", "source_ids": [M378],
  "confidence": "PROBABLE",
  "quote": "NAME OF FATHER James Moore · BIRTHPLACE OF FATHER (State or Country) Ireland",
  "basis": ("A THIRD COUNTRY FOR HIS BIRTHPLACE, and the reason this event is PROBABLE "
            "rather than CONFIRMED is that the record now holds three answers and no "
            "means of choosing. His son Henry's 1907 certificate says IRELAND - read "
            "blind by cowork-opus and cowork-fable, controls passed, both agreeing, "
            "cowork-fable at high confidence and excluding Iceland and Cleveland by "
            "letter count before it would accept a familiar word. His daughter Mattie's "
            "1922 certificate (image 321) says ENGLAND. The family prose says Prince "
            "Edward Island. Two children, two informants, fifteen years apart, two "
            "countries. Recorded as a position in C051, not adopted."),
  "read_by": ("Blind engine readings h1907-f-bp (both strong readers, controls passed, "
              "agreed) and h1907-f-name on image 378."),
  "single_source_reason": ("One certificate for this statement, and it is deliberately "
                           "not corroborated - the other record of the same fact says "
                           "something else, which is the whole point of the event."),
  "note": ("The same England/Ireland split sits on WILLIAM H. STEPHENS of the same town "
           "and the same years (C061): his own 1910 certificate says England, the 1882 "
           "Ohio Falls history says Ireland. Two New Albany families, the same ambiguity. "
           "Worth one look at whether the two records share an informant or a clerk.")},

 {"event_id": "E0325", "type": "attribute", "person_ahn": 43,
  "person_name": "Harriet Barnaby", "date": "1907-04-24", "date_precision": "day",
  "place": "New Albany, Floyd County, Indiana", "source_ids": [M378, M321, M355],
  "confidence": "CONFIRMED",
  "quote": ("MAIDEN NAME OF MOTHER Harriett B[urra/arrass]..l[y] · BIRTHPLACE OF MOTHER "
            "(State or Country) New York  [image 378]  ||  BIRTHPLACE OF MOTHER N.Y.  "
            "[image 321]  ||  Moore, Harriet; born New York  [image 355]"),
  "basis": ("THREE INDEPENDENT RECORDS, THREE INFORMANTS, THREE DECADES, ONE ANSWER: she "
            "was born in NEW YORK. Her son Henry's 1907 certificate (image 378, read "
            "blind by both strong readers, controls passed, both agreeing, both at high "
            "confidence and each arguing the capital Y from its below-line tail); her "
            "daughter Mattie's 1922 certificate (image 321); and the Fairview burial "
            "register of 1889 (image 355), which is the earliest and closest to her. That "
            "is as settled as an informant fact gets. THE SURNAME IS A DIFFERENT MATTER "
            "AND IS NOT CLAIMED HERE: both readers refused it, and see the reading's note."),
  "read_by": ("Blind engine readings h1907-m-bp and h1907-m-maid on image 378, both with "
              "cowork-opus and cowork-fable passing."),
  "note": ("The certificate ALSO makes Henry O. Moore her son - which is why he owned the "
           "Fairview lot she was buried in (image 355 names him as its owner). The record "
           "had carried that lot ownership as 'the lead for the Moore family' since 6 Sep; "
           "it is now explained.")},
]


def main():
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"),
                          encoding="utf-8"))
    ready, owed = {}, {}
    for rid, (reg, text, note, targets) in list(READINGS.items()):
        readers = set()
        for t in targets:
            readers |= {r["reader"] for r in runs if r.get("target_id") == t
                        and r.get("status") == "OK" and r.get("controls_ok")}
        (ready if {"cowork-opus", "cowork-fable"} <= readers else owed)[rid] = sorted(readers)
    for rid in owed:
        del READINGS[rid]
    print("readings with both strong readers: %d" % len(ready))
    for rid, r in owed.items():
        print("  NOT REGISTERED (check Q), second vote owed:", rid, r)

    src = jload("sources.json")
    assert not any(s.get("id") == M378 for s in src)
    sha, dims = add_media()
    print("media 378", sha, dims)
    assert dims == (W, H), dims

    for rid, (reg, text, note, targets) in READINGS.items():
        look.note(os.path.join(WS, SRCFILE), rid,
                  "blind-read region, shown to two strong readers at 2x native",
                  shown_px=reg[2] * 2)
    src.append(SRC)
    jsave("sources.json", src)
    print("sources.json: +1")

    for rid, (reg, text, note, targets) in READINGS.items():
        x, y, w, h = reg
        crop.record(M378, (x / W, y / H, (x + w) / W, (y + h) / H), 2, text, rid,
                    note=note, hand="handwritten", engine_targets=targets)
    print("readings: +%d" % len(READINGS))

    ev = jload("events.json")
    have = {e["event_id"] for e in ev}
    add = [e for e in EVENTS if e["event_id"] not in have]
    ev.extend(add)
    jsave("events.json", ev)
    print("events.json: +%d" % len(add))


if __name__ == "__main__":
    main()
