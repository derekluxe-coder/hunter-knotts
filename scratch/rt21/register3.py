# -*- coding: utf-8 -*-
"""Part 3 - events, identity blocks, conflicts, and the ahn 56/57 correction."""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
M376 = ("media/376_1937_Indiana_death_certificate_16925_Elmer_La_Fayette_Kilgore_"
        "Alexandria_Madison.jpg")
M377 = ("media/377_1900_census_Pipe_Creek_Madison_IN_ED106_sheet13_Leer_household_"
        "Kilgore_stepsons.jpg")
IDX376 = "ancestry:60716:1044691"          # the collection's own index of media/376


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


READ376 = ("Blind engine readings on image 376, cowork-opus AND cowork-fable, all controls "
           "passed: RT21-376-father-name, RT21-376-mother-maiden, RT21-376-birthplace, "
           "RT21-376-spouse, RT21-376-informant, RT21-376-age, RT21-376-burial.")
READ377 = ("Blind engine readings on image 377, cowork-opus AND cowork-fable, all controls "
           "passed: RT23-377-line67-head, RT23-377-line68-wife, RT23-377-line72-elmer.")

EVENTS = [
 {"event_id": "E0316", "type": "death", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1937-05-26", "date_precision": "day",
  "place": "R.R. #1, Alexandria, Monroe Township, Madison County, Indiana",
  "source_ids": [M376], "confidence": "CONFIRMED",
  "quote": ("PLACE OF DEATH County Madison  Incorporated R.R. #1  Town or City Alexandria | "
            "AGE 54 Years 6 Months 0 Days | DATE OF DEATH May 26 1937 | Registered No. 16925"),
  "basis": ("His own death certificate. The AGE row is a blind engine reading "
            "(RT21-376-age) by both strong readers, controls passed, agreed. THE DAY OF DEATH "
            "IS NOT AN ENGINE READING and is marked so: the blind runs on the DATE OF DEATH "
            "row were quarantined because their whole answer - 'd. 26 May 1937' - was inside "
            "the commit message the Claude Code harness injects into every subagent's "
            "start-up context. The day here rests on Ancestry's own index of this certificate "
            "and on the orchestrator's read of the row at magnification, and a clean re-ask "
            "is owed and named in NEXT_SESSION."),
  "read_by": READ376,
  "single_source_reason": ("One certificate, but the death is corroborated in kind by the "
                           "burial three days later on the same page (E0321) and by his "
                           "absence from the whole Indiana 1950 census index (section 12)."),
  "note": ("54 years 6 months before 26 May 1937 puts his birth about 26 November 1882, "
           "which the 1900 census states outright as Nov 1882 (E0322).")},

 {"event_id": "E0317", "type": "parentage", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1937-05-26", "date_precision": "day",
  "place": "Alexandria, Madison County, Indiana",
  "source_ids": [M376, M377], "confidence": "CONFIRMED",
  "parents": ["[G/H]ilbert Kilgore", "Mary Miser"],
  "quote": ("FATHER NAME [G/H]ilbert Kilgore · FATHER BIRTHPLACE (State or country) Indiana · "
            "MOTHER MAIDEN NAME Mary Miser · MOTHER BIRTHPLACE (State or country) Indiana"),
  "basis": ("HIS OWN DEATH CERTIFICATE NAMES BOTH PARENTS, which is the CONFIDENCE_POLICY "
            "standard already used for ahn 88/89 on William H. Stephens's own certificate. "
            "Both name fields were read blind by cowork-opus and cowork-fable with three "
            "same-hand controls each, all passing. The mother's maiden name MARY MISER is "
            "exact agreement between the two readers, each arguing every letter and neither "
            "having the token in its context. The father's given name is DISPUTED on its "
            "capital - opus 'Gilbert', fable 'Hilbert', both reading the body '-ilbert' "
            "identically - and is carried bracketed; Ancestry's index of this certificate "
            "gives Gilbert. THE SURNAME OF THE FATHER IS NOT IN DOUBT AND NEITHER IS THE "
            "FACT THAT HE IS A KILGORE AND NOT A LEER: the 1900 census (image 377) enters "
            "Elmer as STEP-SON of the head Charles M. Leer, so the schedule states for Elmer "
            "himself that the man of that house was not his father. The informant on the "
            "certificate is Imogene Fleen[e/o]r, Elmer's own daughter (aged 5 in his 1910 "
            "household, image 361), which is a child reporting her grandparents."),
  "read_by": READ376 + " " + READ377,
  "single_source_reason": ("The parents' names come from one certificate, but the LINK is "
                           "corroborated by a second independent document: the 1900 census "
                           "makes Elmer a step-son in the household of the man his mother "
                           "married in 1889, which is only possible if his father was a "
                           "different man, a Kilgore."),
  "note": ("THIS EVENT REPLACES THE PEOPLE THE CHART CARRIED AT ahn 56 AND ahn 57 - see "
           "C063 and C064.")},

 {"event_id": "E0318", "type": "birth", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1882-11", "date_precision": "month",
  "place": "Windfall, Tipton County, Indiana",
  "source_ids": [M376, M377], "confidence": "CONFIRMED",
  "quote": ("BIRTHPLACE (State or country) Windfall, Ind. | AGE 54 Years 6 Months 0 Days  "
            "[image 376]  ||  [ditto rule for the surname] Elmer - Step-son - w m Nov. 1882 "
            "17 S  [image 377]"),
  "basis": ("TWO INDEPENDENT DOCUMENTS, thirty-seven years apart, by different clerks. The "
            "1900 census states the month and year of birth outright: Nov. 1882, age 17, read "
            "blind by both strong readers at high confidence. The 1937 certificate gives the "
            "place - Windfall, Ind., exact agreement between both blind readers including the "
            "comma and the abbreviation point - and an age of 54 years 6 months 0 days at "
            "death on 26 May 1937, which computes to about 26 November 1882 and agrees with "
            "the census to the month. WINDFALL IS IN TIPTON COUNTY, and Tipton County is what "
            "his son Fred's 1908 birth certificate (image 360) gives as Elmer's birthplace - "
            "a third document, read at another sitting. The DAY is not claimed: the "
            "certificate's day-count is a computed figure and the census gives no day."),
  "read_by": READ376 + " " + READ377,
  "note": ("The chart carried '1882' as prose with no document of any kind behind it "
           "(section 12: 'the 1882 is prose'). It is now on two records and refined to a "
           "month. This is also what makes the 1889 Tipton marriage impossible as his "
           "parents' marriage: a couple who married in September 1889 did not produce a son "
           "in November 1882.")},

 {"event_id": "E0319", "type": "occupation", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1937-05-26", "date_precision": "day",
  "place": "R.R. #1, Alexandria, Madison County, Indiana",
  "source_ids": [M376], "confidence": "CONFIRMED",
  "quote": ("OCCUPATION  Trade, profession, or particular kind of work done, as spinner, "
            "sawyer, bookkeeper, etc.: Farmer"),
  "basis": ("His own death certificate. 'Farmer' was one of the four same-hand single-word "
            "controls used on this document, so it was transcribed by both strong readers on "
            "every run that used it and passed every time - eight independent passing "
            "transcriptions of that one word."),
  "read_by": READ376,
  "single_source_reason": ("One certificate. In 1910 he was a salesman in a butcher shop "
                           "(image 361) and in 1900 a delivery wagon driver (image 377), so "
                           "the farming is late in life and is not corroborated elsewhere yet."),
  "note": ("His son Fred's 1908 birth certificate gives Elmer's occupation as Butcher; the "
           "1916 Madison County rural directory has a Kilgore farming on RFD 17 out of "
           "Alexandria (section 12). Not the same claim, not merged.")},

 {"event_id": "E0320", "type": "marital_status", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1937-05-26", "date_precision": "day",
  "place": "Alexandria, Madison County, Indiana",
  "source_ids": [M376], "confidence": "CONFIRMED",
  "spouse_name": "Laura Kilgore",
  "quote": ("Single, Married, Widowed or Divorced (write the word): Married | HUSBAND of "
            "(or) WIFE of  Laura Kilgore"),
  "basis": ("His own death certificate, both fields. 'Married' was one of the four same-hand "
            "controls and passed on every run that used it; 'Laura Kilgore' is a blind "
            "reading by both strong readers, controls passed, agreed. NO SPOUSE AHN IS "
            "CARRIED: Laura is not the chart's ahn 29. Hazel M. Walker (ahn 29) died in 1920 "
            "and check M forbids linking an event of 1937 to a person dead since then; Laura "
            "is a later wife and is not on the chart."),
  "read_by": READ376,
  "single_source_reason": ("The second marriage is stated only here so far; Laura Kilgore has "
                           "no record of her own in this record and no marriage record has "
                           "been looked for.")},

 {"event_id": "E0321", "type": "burial", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1937-05-29", "date_precision": "day",
  "place": "a cemetery at Alexandria, Madison County, Indiana whose name is unresolved on the image",
  "source_ids": [M376], "confidence": "CONFIRMED",
  "quote": ("PLACE OF BURIAL OR REMOVAL  alexandria ; [unresolved] View Cemetery  Date "
            "May 29 19[37]"),
  "basis": ("His own death certificate. Read blind by both strong readers, controls passed, "
            "agreed on the town and the date - AND BOTH REFUSED THE CEMETERY'S FIRST WORD, "
            "whose ascender zone lies under the printed label so that ink cannot be separated "
            "from type. One reader pushed the crop to 8x and reported the limit is the scan, "
            "not the magnification; the other said several familiar cemetery names would fit "
            "and it would not choose. THE NAME IS THEREFORE NOT CLAIMED. Find a Grave has "
            "this family at Park View Cemetery, Alexandria - a lead for the next session, not "
            "a reading, and it is not written into the place."),
  "read_by": READ376,
  "single_source_reason": ("One certificate; the cemetery's own register has not been "
                           "consulted and would also settle the unresolved word.")},

 {"event_id": "E0322", "type": "household", "person_ahn": 28,
  "person_name": "Elmer L. Kilgore", "date": "1900-06-11", "date_precision": "day",
  "place": ("2316 East South Street, Elwood City ward 2, Pipe Creek Township, Madison "
            "County, Indiana"),
  "source_ids": [M377], "confidence": "CONFIRMED",
  "quote": ("[ditto rule for the surname] Elmer - Step-son - w m Nov. 1882 17 S  "
            "[dwelling 80, family 311, line 72; the head of the family on line 67 is "
            "'Leer, Charles M - Head - w m Oct 1848 51 M 10']"),
  "basis": ("THE DOCUMENT THAT SETTLES WHOSE SON HE IS NOT. The 1900 schedule's printed "
            "column header is 'Relationship of each person to the head of the family', so the "
            "entry STEP-SON is a statement about Elmer himself. Read blind by cowork-opus and "
            "cowork-fable, controls passed, both at high confidence, both reporting "
            "independently that the surname position is a DITTO RULE and both declining to "
            "write any surname into it. The head, Charles M. Leer, is entered as married TEN "
            "YEARS - i.e. about 1890, which matches the Tipton index entry of 9 Sept 1889 "
            "(images 140/141) reading 'LEER, Charles M. x KILGORE, Mary J.' exactly as "
            "printed. So the index was never transposed: Mary J. was a Kilgore widow who "
            "married Charles Leer, and the Kilgore boys in the house are hers."),
  "read_by": READ377,
  "single_source_reason": ("One census page, but its statement is corroborated by the 1889 "
                           "marriage index (images 140/141) and by the 1937 certificate's "
                           "naming of a Kilgore father (image 376)."),
  "note": ("A SECOND KILGORE STEP-SON is on line 71, Joseph, born June 1878 - read by one "
           "strong reader so far, the second vote owed, and therefore not registered as a "
           "reading. Elmer is not an only child of that first marriage.")},

 {"event_id": "E0323", "type": "household", "person_ahn": 57,
  "person_name": "Mary J. Miser", "date": "1900-06-11", "date_precision": "day",
  "place": ("2316 East South Street, Elwood City ward 2, Pipe Creek Township, Madison "
            "County, Indiana"),
  "source_ids": [M377], "confidence": "CONFIRMED",
  "quote": ("[ditto rule for the surname], Mary J. - Wife - w f Aug 185[1/7] 48 M 10 - "
            "4 [children born]"),
  "basis": ("Her own line in the 1900 census, read blind by both strong readers with controls "
            "passed. She is the wife of the head, married ten years, born August 1851 (the "
            "final digit of the year is bracketed by one reader, and the age 48 against a "
            "1 June 1900 census day requires 1). SHE IS THE MOTHER OF FOUR CHILDREN BORN - "
            "the figure in that column - and the only children in the house who are not the "
            "head's own sons are the two Kilgore step-sons. Her identification as ahn 57 is "
            "in ID009."),
  "read_by": READ377,
  "single_source_reason": ("One census page for these particulars; her identity as Elmer's "
                           "mother rests on the certificate (image 376) and the 1889 marriage "
                           "index (images 140/141) as well."),
  "note": ("The chart carried her as 'Mary J. Leer' - Leer being her SECOND husband's "
           "surname, taken by the old cards for her own. Her maiden name is MISER, from her "
           "son's own death certificate. See C064.")},
]


def main():
    ev = jload("events.json")
    have = {e["event_id"] for e in ev}
    for e in EVENTS:
        assert e["event_id"] not in have, e["event_id"]
    ev.extend(EVENTS)
    jsave("events.json", ev)
    print("events.json: +%d (E0316-E0323)" % len(EVENTS))


if __name__ == "__main__":
    main()
