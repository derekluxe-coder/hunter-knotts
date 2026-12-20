#!/usr/bin/env python3
"""Register the birth event ahn 49 has never had, now that her death date exists.

WHY THIS COULD NOT BE REGISTERED BEFORE TODAY, AND CAN BE NOW. Her death
certificate states two things about when she was born: a DATE OF BIRTH field
(April 19, with the year figure overwritten, read '18[5?][1?]' by one family and
reported as written-over by the other) and an AGE at death (66 years 3 months
16 days, read unhedged by both families). An age is only a date if you know the
day it was counted back from. Until 18 Sep the record held no date of death at
all, so the age could not be turned into anything. E0340 now carries 3 June 1917,
so it can.

WHAT THE ARITHMETIC GIVES, and every road lands in the same year:
  (a) 66y 3m 16d before 3 June 1917 is 15 February 1851.
  (b) 66 COMPLETED YEARS at 3 June 1917 means born after 3 June 1850 and on or
      before 3 June 1851; the stated birth month and day, 19 April, fall inside
      that window only in 1851.
  (c) the date-of-birth field's own year figure was read '18[5?][1?]'.

WHAT IS REGISTERED IS THE YEAR ONLY, AND THAT IS DELIBERATE. Roads (a) and (b)
disagree with each other by two months and one day - 15 February against
19 April - so the certificate contradicts itself on the MONTH AND DAY while
agreeing with itself on the YEAR. C067 already records that the day and month
are not established; today's death date sharpens that disagreement rather than
removing it, so nothing here entitles this session to reverse it. The quote
carries April 19 verbatim; the registered date does not.

WHAT IS NEW, stated narrowly: 1850 and 1852 are now excluded. Before the death
date existed the age could not exclude anything. This does not close C067 - the
conflict is an IDENTITY question with five named hypotheses, not merely a date -
and C067 is updated, not closed.

PROBABLE, NOT CONFIRMED, for three reasons written onto the event: one source;
the whole calculation rests on E0340, which is itself PROBABLE, so this cannot
be graded above it; and the two statements it rests on contradict each other on
the month and day.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

IMG = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"

BASIS = (
    "THE BIRTH EVENT ahn 49 HAS NEVER HAD. Her card has read '? - ?' for her "
    "whole time on the chart, and until 18 Sep 2026 this could not be fixed "
    "from the document the record already held, for a reason worth stating: "
    "her death certificate gives her AGE at death (66 years 3 months 16 days) "
    "and an age is not a date until you know the day it was counted back from. "
    "The record held no date of death at all. E0340 now carries 3 June 1917, "
    "so the age is finally checkable. "
    "THREE ROADS, ALL LANDING IN 1851. (a) 66 years 3 months 16 days before "
    "3 June 1917 is 15 February 1851. (b) 66 COMPLETED YEARS at 3 June 1917 "
    "means she was born after 3 June 1850 and on or before 3 June 1851; the "
    "birth month and day stated on the same certificate, 19 April, fall inside "
    "that window only in 1851. (c) the date-of-birth field's own year figure "
    "was read '18[5?][1?]' by cowork-fable, which is 1851 if the bracketed "
    "digits are what they appear to be, and which is recorded as NOT committed "
    "to. Two further documents agree with the year without being part of the "
    "calculation: media/381, the 1880 Union Township sheet, gives Joseph's "
    "wife as 28 at her last birthday on 1 June 1880 (born about 1851-52), and "
    "E0327 has ahn 49 marrying in Rush County in 1871, which fits a woman born "
    "about 1851 and fits a woman born 1842 far less well. "
    "1850 AND 1852 ARE NOW EXCLUDED, and that exclusion is the thing today's "
    "death date bought: 19 April 1850 would have made her 67 at death, not 66, "
    "and 19 April 1852 would have made her 65. Before 18 Sep the age excluded "
    "nothing because there was no day to count back from. "
    "THE YEAR ONLY IS REGISTERED, AND THE MONTH AND DAY ARE NOT. The "
    "certificate contradicts itself: road (a) lands on 15 February 1851 and "
    "road (b) on 19 April 1851, two months and one day apart. Both blind "
    "reviewers of E0332 confirmed that discrepancy independently. It is the "
    "YEAR the two fields agree on and the year is what is claimed here. The "
    "quote below carries 'April 19' because that is what the document says; "
    "the registered date does not, because one field stating it while another "
    "field on the same sheet contradicts it is not an established day."
)

WHY_PROBABLE = (
    "WHY PROBABLE AND NOT CONFIRMED, stated so no later session has to guess. "
    "(1) ONE SOURCE: there is exactly one Indiana State Board of Health "
    "certificate per death, and both statements this rests on - the age and the "
    "date-of-birth field - are on that one sheet. media/381 and E0327 agree "
    "with the year but neither states a birth date, so neither is a second "
    "document OF THIS FACT. (2) IT CANNOT BE GRADED ABOVE WHAT IT RESTS ON: "
    "the whole calculation counts back from E0340, the date of death, which is "
    "itself PROBABLE and whose own earlier narrow-crop dispute "
    "(E0332-dod-disputed) still stands unwithdrawn. A conclusion drawn from a "
    "PROBABLE date cannot be CONFIRMED. If the month of death were wrong the "
    "year computed here would move: 66y 3m 16d before 3 APRIL 1917 would land "
    "in December 1850. (3) THE TWO STATEMENTS CONTRADICT EACH OTHER on the "
    "month and day, so the sheet is demonstrably not internally reliable about "
    "this person's birth, and that has to count against the year as well as "
    "against the day. "
    "WHAT WOULD RAISE THIS TO CONFIRMED, or overturn it: a third independent "
    "age or date. Her 1871 Rush County marriage record (E0327, media/379) may "
    "carry the bride's age and has not been read for it. The 1860 and 1870 "
    "censuses of the Sherry household would each give one, and the 1860 Jackson "
    "Township, Rush County SHERRY household is already named in the queue and "
    "has never been captured. A cemetery or memorial record would give a birth "
    "year directly."
)

NOTE = (
    "THIS EVENT ADDS NO PERSON AND FILLS NO SLOT. ahn 49 is already on the "
    "chart; this puts a year on a card that has read '? - ?'. "
    "IT DOES NOT CLOSE C067, and must not be read as doing so. C067 is an "
    "IDENTITY question with five named hypotheses - including that Joseph "
    "married twice and the woman in the 1880 Rush County household is not "
    "ahn 49 at all - and a birth year does not decide between them. What it "
    "does is narrow the date leg of that conflict by excluding 1850 and 1852. "
    "THE MONTH AND DAY ARE NOT REGISTERED and 19 April must not be copied out "
    "of the quote into the chart by a later session. If a third document gives "
    "a birth date, read this event's basis before reconciling anything: the two "
    "candidate days already on the table are 19 April (stated) and 15 February "
    "(computed from the stated age), and a third document agreeing with either "
    "one is a real result. "
    "THE BIRTHPLACE IS NOT REGISTERED EITHER. The band read for E0332-identity "
    "does not carry a birthplace field, and the two census pages that say "
    "'Indiana' are media/381 and media/351 - the very two documents C067 is "
    "about, so neither can be used to place her birth while the identity "
    "question they raise is open."
)

READ_BY = (
    "No new pixels were read for this event. It rests on two readings already "
    "registered and already read blind by both required reader families, one "
    "vote each, uncontrolled: E0332-identity (the decedent's own particulars, "
    "carrying DATE OF BIRTH April 19, 18[5?][1?] and AGE 66 years 3 months "
    "16 days; cowork-opus r0490_20260917_210754 and cowork-fable "
    "r0490_20260917_210755) and E0332-physician (the date of death, read by "
    "both families on 18 Sep and registered as E0340). What is new here is "
    "ARITHMETIC over those two readings, not a reading, and it is labelled as "
    "such rather than dressed as a third witness."
)

NEW = {
    "event_id": "E0343",
    "type": "birth",
    "person_ahn": 49,
    "person_name": "Susanna Knott(s)",
    "date": "1851",
    "date_precision": "year",
    "place": "[birthplace NOT ESTABLISHED - see note]",
    "source_ids": [IMG],
    "confidence": "PROBABLE",
    "identity_id": "ID014",
    "reading_id": "E0332-identity",
    "reading_ids": ["E0332-identity", "E0332-physician"],
    "engine_targets": ["in1917-cert104-identity", "in1917-cert104-physician"],
    "quote": ("FULL NAME: Susan Knotts | DATE OF BIRTH: April 19, 18[5?][1?] | "
              "AGE: 66 years 3 months 16 days | DATE OF DEATH: June 3, 1917"),
    "basis": BASIS + " " + WHY_PROBABLE,
    "note": NOTE,
    "read_by": READ_BY,
    "single_source_reason": (
        "Both statements the year is computed from - the age at death and the "
        "date-of-birth field - are on one sheet, her own Indiana death "
        "certificate, and only one such certificate exists per death. The two "
        "documents that agree with the year, media/381 (wife aged 28 in June "
        "1880) and E0327 (a Rush County marriage in 1871), corroborate the "
        "DECADE and neither states a birth date, so neither is a second source "
        "of this fact and neither is presented as one. The grade is PROBABLE "
        "rather than CONFIRMED for that reason among the three given in the "
        "basis."),
    "derived_from": ["E0340", "E0332"],
}


def main():
    evs = json.load(open("record/events.json", encoding="utf-8"))
    if any(e["event_id"] == NEW["event_id"] for e in evs):
        raise SystemExit("REFUSED: %s already exists" % NEW["event_id"])
    if not any(e["event_id"] == "E0340" for e in evs):
        raise SystemExit("REFUSED: E0340 (the date of death) is not registered; "
                         "the whole calculation rests on it")
    evs.append(NEW)
    write_atomic("record/events.json", evs)
    print("registered", NEW["event_id"], NEW["type"], NEW["date"],
          NEW["confidence"])


if __name__ == "__main__":
    main()
