# -*- coding: utf-8 -*-
"""Part 2 of the 10 Sep 2026 registration - sources, readings, events, identity
blocks, conflicts and the ahn 56/57 correction.  Run after register.py's tables
are importable; it imports them rather than repeating them.
"""
import datetime as dt
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
sys.path.insert(0, os.path.join(WS, "scratch", "rt21"))
REC = os.path.join(WS, "record")

import crop
import look
from register import M376, M377, CAPTURED, ROUTE, SRCFILE, READINGS, add_media


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


CAP376 = (
 "CAPTURED 9 Sep 2026 23:37 ET at native resolution (research browser, tile capture, "
 "scratch/rt21/cap.py; 2651x2411) from Ancestry collection 60716 'Indiana, U.S., Death "
 "Certificates, 1899-2017', image 45232_356197-01932, record 1044691 - under route RT0021, "
 "written 9 Sep 2026 20:42:47 ET, BEFORE the capture (check P). The 9 Sep session had this "
 "record located in the index and BLOCKED on the image, believing the results table had no "
 "reachable row link; it has one - the previous selector was simply wrong, and a recursive "
 "anchor walk found the record and viewer hrefs at once. "
 "INDIANA STATE BOARD OF HEALTH, STANDARD CERTIFICATE OF DEATH, registered no. 16925, local "
 "no. 5[?]: ELMER LA FAYETTE KILGORE, of R.R. #1, Alexandria, Monroe Township, Madison "
 "County; male, white, MARRIED, husband of LAURA KILGORE; AGE 54 years 6 months 0 days; "
 "occupation FARMER; BIRTHPLACE WINDFALL, IND.; FATHER [G/H]ILBERT KILGORE, born Indiana; "
 "MOTHER'S FULL MAIDEN NAME MARY MISER, born Indiana; INFORMANT IMOGENE FLEEN[E/O]R of "
 "Alexandria; died 26 May 1937; buried 29 May 1937 in a cemetery whose first word neither "
 "blind reader would resolve ('[?] View Cemetery'); embalmer's licence 3326; filed 29 May "
 "1937. Seven regions were read BLIND by cowork-opus AND cowork-fable with three same-hand "
 "single-word controls each (Male, White, Married, Farmer), cut by hand, proved by eye to "
 "hold one complete word with white margin, and run with --pad 0; 14 runs, 42 controls, 42 "
 "passed, none void. The day of death and the full name are NOT engine readings: their whole "
 "answer was in the readers' injected start-up context (see the readings' notes), those four "
 "runs are quarantined unpublished, and a clean re-ask is owed. The day of death here is "
 "Ancestry's index of this certificate plus the orchestrator's own read of the DATE OF DEATH "
 "row, marked as such.")

CAP377 = (
 "CAPTURED 9 Sep 2026 23:57 ET at native resolution (research browser, tile capture, "
 "scratch/rt23/cap.py; 3702x3680) from Ancestry collection 7602, 1900 U.S. federal census, "
 "image 4118637_00843 - under route RT0023, written 9 Sep 2026 23:51:56 ET, BEFORE the "
 "capture (check P). TWELFTH CENSUS OF THE UNITED STATES, SCHEDULE No. 1 - POPULATION. "
 "State Indiana, county Madison, Pipe Creek Township, Elwood City, ward 2, Enumeration "
 "District 106, sheet 13, enumerated 11 June 1900 by Noble Knotts. Dwelling 80, family 311, "
 "East South Street no. 2316, lines 67-73: LEER, CHARLES M., Head, w m Oct 1848, 51, M 10 "
 "years, born Indiana, parents Kentucky, poultry buyer; Mary J., Wife, w f Aug 1851, 48, "
 "M 10 years, FOUR children born; Edward, Son, w m July 1874, 25, S; Sumner, Son, w m Jan "
 "1879, 21, S; KILGORE, JOSEPH, STEP-SON, w m June 1878, 21, S; Elmer, STEP-SON, w m Nov. "
 "1882, 17, S, delivery wagon driver; LEER, DAVID M., Father, w m Aug 1824, 75, Wd, born "
 "Kentucky. Four lines were put BLIND to cowork-opus AND cowork-fable with three same-hand "
 "single-word controls each (Father, Daughter, Baker) at --pad 0, the regions placed off the "
 "schedule's own row rules. At registration three of the four - lines 67, 68 and 72, which "
 "are the lines this record turns on - had BOTH votes recorded and passing: 6 runs, 18 "
 "controls, 18 passed, none void. Line 71 (Joseph Kilgore) had cowork-fable passing and its "
 "cowork-opus run still in flight; it is NOT registered as a reading here and is carried in "
 "the transcription below as the orchestrator's read, with the second vote owed. 'Son' was "
 "deliberately not used as a control because two of the four targets answer 'Step-son' "
 "(rule 26a). Lines 69, 70 and 73 and the nativity, occupation and education columns are the "
 "orchestrator's read at magnification and are marked as such, not as engine readings.")

SRC376 = {
 "id": M376, "image": M376, "thumb": "mediacat/376_t.jpg", "on_server": True,
 "route_id": "RT0021", "captured": CAPTURED[M376], "caption": CAP376,
 "repository": ("Indiana Archives and Records Administration, Indianapolis; Indiana State "
   "Board of Health death certificates 1900-2017, microfilm, year 1937 roll 06; via "
   "Ancestry.com collection 60716, record 1044691, image 45232_356197-01932, viewer "
   "https://www.ancestry.com/imageviewer/collections/60716/images/45232_356197-01932"),
 "citation": ("Indiana State Board of Health, Standard Certificate of Death, registered no. "
   "16925 (1937), Elmer La Fayette Kilgore, Alexandria, Madison County, Indiana; Indiana "
   "Archives and Records Administration; Ancestry collection 60716, record 1044691; captured "
   "9 Sep 2026 after the route line was written."),
 "transcription": (
   "PLACE OF DEATH  County Madison  Incorporated R.R. #1  Town or City Alexandria | "
   "FULL NAME Elmer La Fayette Kilgore [orchestrator's read; see the caption - the blind runs "
   "on this line are quarantined for a context leak] | Residence: No. R.R. #1 Alexandria Ind. | "
   "PERSONAL AND STATISTICAL PARTICULARS - SEX Male | COLOR OR RACE White | Single, Married, "
   "Widowed or Divorced: Married | HUSBAND of (or) WIFE of Laura Kilgore | AGE 54 Years "
   "6 Months 0 Days | OCCUPATION Trade, profession, or particular kind of work done: Farmer | "
   "BIRTHPLACE (State or country) Windfall, Ind. | FATHER NAME [G/H]ilbert Kilgore | FATHER "
   "BIRTHPLACE (State or country) Indiana | MOTHER MAIDEN NAME Mary Miser | MOTHER BIRTHPLACE "
   "(State or country) Indiana | INFORMANT Imogene Fleen[e/o]r (Address) Alexandria Ind. | "
   "PLACE OF BURIAL OR REMOVAL alexandria; [unresolved] View Cemetery  Date May 29 1937 | "
   "UNDERTAKER Davis & Strie[d]er  ADDRESS Alexandria | WAS THE BODY EMBALMED? Yes  "
   "EMBALMER'S LICENSE No. 3326 | Filed 5/29 1937 | MEDICAL CERTIFICATE OF DEATH - DATE OF "
   "DEATH May 26 1937 [orchestrator's read; quarantined runs, re-ask owed] | Registered No. "
   "16925.  [The printed headings above are transcribed with the handwriting because they are "
   "on the page: they are what tells a reader which blank each written value answers.]"),
 "transcription_note": ("Printed form headings are transcribed together with the handwritten "
   "entries, per the 5 Sep practice; the ratio of machine-readable text on this page is the "
   "printed form, not the hand."),
 "people": [{"id": "P0028", "basis": "subject"}],
}

SRC377 = {
 "id": M377, "image": M377, "thumb": "mediacat/377_t.jpg", "on_server": True,
 "route_id": "RT0023", "captured": CAPTURED[M377], "caption": CAP377,
 "repository": ("United States, Bureau of the Census, Twelfth Census of the United States, "
   "1900, NARA microfilm T623 roll 386; via Ancestry.com collection 7602, image "
   "4118637_00843, viewer https://www.ancestry.com/imageviewer/collections/7602/images/"
   "4118637_00843"),
 "citation": ("1900 U.S. federal census, Pipe Creek Township, Madison County, Indiana, "
   "Enumeration District 106, sheet 13 (Elwood City, ward 2), dwelling 80, family 311, lines "
   "67-73; NARA T623 roll 386; Ancestry collection 7602; captured 9 Sep 2026 after the route "
   "line was written."),
 "transcription": (
   "TWELFTH CENSUS OF THE UNITED STATES. SCHEDULE No. 1 - POPULATION. State Indiana. County "
   "Madison. Township or other division of county Pipe Creek Township. Name of incorporated "
   "city, town, or village Elwood City. Ward of city 2. Enumeration District No. 106. Sheet "
   "No. 13. Enumerated by me on the Eleventh day of June, 1900, Noble Knotts, Enumerator. | "
   "Printed column headings: LOCATION - Street, House Number, Number of dwelling in order of "
   "visitation, Number of family in order of visitation | NAME of each person whose place of "
   "abode on June 1, 1900, was in this family. Enter surname first, then the given name and "
   "middle initial, if any | RELATION - Relationship of each person to the head of the family "
   "| PERSONAL DESCRIPTION - Color or race; Sex; DATE OF BIRTH Month, Year; Age at last "
   "birthday; Whether single, married, widowed, or divorced; Number of years of present "
   "marriage; Mother of how many children; Number of these children living | NATIVITY - Place "
   "of birth of this person; of father of this person; of mother of this person | CITIZENSHIP "
   "| OCCUPATION, TRADE, OR PROFESSION | EDUCATION | OWNERSHIP OF HOME. | "
   "East South Street, 2316, dwelling 80, family 311: | line 67  Leer, Charles M. - Head - "
   "w m Oct 1848 51 M 10 - Indiana / Kentucky / Kentucky - Poultry buyer | line 68  [ditto], "
   "Mary J. - Wife - w f Aug 185[1/7] 48 M 10, 4 [children born] - Indiana / Indiana / "
   "Indiana | line 69  [ditto], Edward - Son - w m July 1874 25 S - Indiana | line 70  "
   "[ditto], Sumner - Son - w m Jan 1879 21 S - Indiana - Day laborer | line 71  Kil[g/c]ore, "
   "Joseph - Step-son - w m June 18[9/7]8 21 S - Indiana | line 72  [ditto], Elmer - Step-son "
   "- w m Nov. 1882 17 S - Indiana - Delivery wagon driver | line 73  Leer, David M. - Father "
   "- w m Aug 1824 75 Wd - Kentucky.  [Lines 69, 70 and 73 and the nativity, occupation and "
   "education columns are the orchestrator's read at magnification, not engine readings.]"),
 "transcription_note": ("The schedule's printed headings are transcribed with the "
   "handwriting because they are on the page and they are what makes each written value "
   "answerable; the OCR-readable text of a census sheet is almost entirely the printed form."),
 "people": [{"id": "P0028", "basis": "subject"}],
}


def main():
    runs = {r["run_id"]: r for r in json.load(
        open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"),
             encoding="utf-8"))}
    # check Q: a handwritten reading needs cowork-opus AND cowork-fable, both passing
    # controls. A target that has only one vote yet is NOT registered as a reading -
    # it is left for the run that is still in flight and named as owed in the caption.
    ready, owed = {}, {}
    for rid, (_m, _reg, _t, _n, targets) in list(READINGS.items()):
        readers = set()
        for tgt in targets:
            readers |= {r["reader"] for r in runs.values()
                        if r.get("target_id") == tgt and r.get("status") == "OK"
                        and r.get("controls_ok")}
        if {"cowork-opus", "cowork-fable"} <= readers:
            ready[rid] = sorted(readers)
        else:
            owed[rid] = sorted(readers)
            del READINGS[rid]
    print("engine ledger: %d readings with both strong readers passing" % len(ready))
    for rid, r in owed.items():
        print("  NOT REGISTERED (check Q), second vote owed: %s has only %s" % (rid, r))

    src = jload("sources.json")
    have = {s.get("id") for s in src}
    assert M376 not in have and M377 not in have

    dims = {}
    for m in (M376, M377):
        sha, dims[m] = add_media(m)
        print("media", m.split("/")[1][:44], sha, dims[m])

    for rid, (m, reg, _t, _n, targets) in READINGS.items():
        e = look.note(os.path.join(WS, SRCFILE[m]), rid,
                      "blind-read region, shown to two strong readers at 2x native",
                      shown_px=reg[2] * 2)
        assert e["under_native"] is False, (rid, e)
    print("look.py: %d regions logged at or above native resolution" % len(READINGS))

    src.append(SRC376)
    src.append(SRC377)
    jsave("sources.json", src)
    print("sources.json: +2")

    for rid, (m, reg, text, note, targets) in READINGS.items():
        w, h = dims[m]
        x, y, rw, rh = reg
        crop.record(m, (x / w, y / h, (x + rw) / w, (y + rh) / h), 2, text, rid,
                    note=note, hand="handwritten", engine_targets=targets)
    print("readings: +%d, all hand=handwritten with two strong readers each" % len(READINGS))


if __name__ == "__main__":
    main()
