# -*- coding: utf-8 -*-
"""Fold the final review round (RV020 verifier / RV021 second opinion) into the record.

BOTH CAUGHT THEIR DECOYS. RV020 caught the surname plant and RV021 caught an age plant,
each proved against same-page specimens rather than against plausibility, so both passes
are VALID and everything they found counts.

RV021 IS THE MOST USEFUL REVIEW THIS PROJECT HAS HAD, and the reason is that it found an
error that would have COST THE NEXT SESSION ITS TIME: my own sentence describing the
research lead reads, in its natural sense, as the exact opposite of what the document
says. Every one of its findings is folded in below.
"""
import json
import os

REC = r"C:\Users\derek\hunter-knotts\record"
M381 = "media/381_1880_census_Union_Twp_Rush_Co_Indiana_ED84_page5_dwelling35.jpg"


def jl(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def js(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"), indent=1,
              ensure_ascii=False)


# --- 1. the backwards research lead, which is the worst of it -----------------
BAD = ("an Indiana-born farmer whose father AND mother were both born in that state is "
       "uncommon in this county, and it is the key into the 1850 and 1860 censuses of Rush "
       "County for a Knott(s) household headed by parents born there.")
GOOD = ("the abbreviation on the paper is 'Del.' and THE EXPANSION TO DELAWARE IS THE "
        "READER'S, NOT THE ENUMERATOR'S - the page writes the abbreviation and a stop. "
        "Taking it as Delaware, the lead is this, and RV021 had to correct me because I "
        "wrote it backwards the first time: LOOK FOR A KNOTT(S) HOUSEHOLD IN RUSH COUNTY IN "
        "1850 AND 1860 HEADED BY A DELAWARE-BORN COUPLE WITH INDIANA-BORN CHILDREN - not "
        "for Indiana-born parents, which describes a large fraction of the county and is "
        "what my first wording actually said. Delaware is a tiny source state for Indiana "
        "settlement, which is what makes this filter discriminating. The head himself was "
        "born in Indiana about 1841-42, so the family's arrival in Indiana dates to before "
        "about mid-1841, and the two parents were a married couple who migrated together. "
        "None of that is a name, so none of it fills a slot.")

ADD = (
 " || FINAL REVIEW ROUND - RV020 (verifier, opus) AND RV021 (second opinion, fable), BOTH "
 "VALID, BOTH DECOYS CAUGHT, AND BETWEEN THEM SEVEN MORE CORRECTIONS OF MINE. "
 "(1) THE RESEARCH LEAD WAS WRITTEN BACKWARDS and both reviewers caught it independently: "
 "my sentence said 'born in that state', whose nearest antecedent is Indiana, when the "
 "cells say Del. A reader stripping context would have gone looking for Indiana-born "
 "parents. Rewritten above. "
 "(2) THE WORD DELAWARE NEVER APPEARED. RV021 counted: 'Del.' sixteen times in the package, "
 "'Delaware' zero. The page writes an abbreviation and a stop; the expansion is the "
 "reader's and is now labelled as such. "
 "(3) 'AHN 48's PARENTS' AND 'SLOTS 96 AND 97' PRESUPPOSED THE IDENTIFICATION the same "
 "caption calls unsettled. RV021: 'it will not let a state stand in for a name, and then it "
 "lets an argued identification stand in for a proven one.' The finding is therefore "
 "stated as THE BIRTH STATE OF BOTH PARENTS OF THE HEAD OF DWELLING 35, and the slot "
 "numbers are not invoked until C067 closes. "
 "(4) THE CIVIL-CONDITION COLUMNS WERE NEVER READ, and they are the best relationship ink "
 "on the page. Both reviewers independently place the marks: JOSEPH AND SUE ARE EACH MARKED "
 "IN COLUMN 10, MARRIED; the four daughters in column 9, SINGLE; and column 12, married "
 "within the census year, is BLANK on all six rows, so no marriage took place in 1879-80. "
 "RV021 proved the alignment by stacking the printed headings above the data rows rather "
 "than by eye. This is recorded as the REVIEWERS' finding, agreed by two of them "
 "independently; it was not put to the blind reading engine and a controlled read of those "
 "columns is owed. "
 "(5) THE SURNAME OF FIVE OF THE SIX PEOPLE IS NOT IN INK. Column 3 carries a long ditto "
 "DASH on lines 43-47; only the head's line has the surname written. By this record's own "
 "standard - it went out of its way to warn that '[head]' is not on the paper - that had to "
 "be said, and it is said now. "
 "(6) CORA AND FLORA ARE BOTH 7, side by side, and the record stated it as if unremarkable. "
 "Two consecutive daughters of the same age is either twins, or siblings born ten to twelve "
 "months apart inside one census year, or a residual misreading. RV020 re-read Cora's digit "
 "at 10x after first taking it for a 9 and confirmed the 7 against this hand's 7 in '37' and "
 "'27' and against its closed-bowl 9 in '29' and '49'. Flagged here so the next session does "
 "not trip on it. "
 "(7) THERE IS EXACTLY ONE KNOTT(S) HOUSEHOLD ON THIS PAGE. RV021 read the whole sheet: "
 "lines 1-50 cover dwellings 27-36 - Hinchman, Fisher, Coon, Huber, Cline, Downs, Kiser, "
 "Slack, Peters, Knotts, Wilson. That is a negative fact only the holder of the image can "
 "record and it bears directly on C067's third hypothesis. "
 "ALSO NOTED AND NOT YET FIXED: the transcription's row still prints '[head]' and walks it "
 "back only in a trailing note, so row and note contradict each other on their face (RV020); "
 "and the bracket convention is overloaded - it marks editorial inference, column labels AND "
 "real ink ('[attended school]' is a real tick), so stripping brackets now deletes ink "
 "(RV021). Both are presentation defects in how this record writes transcriptions, they "
 "affect more sources than this one, and they are engineering debt 25.")


def main():
    s = jl("sources.json")
    for x in s:
        if x.get("id") != M381:
            continue
        assert BAD in x["caption"], "the backwards sentence is not where it was"
        x["caption"] = x["caption"].replace(BAD, GOOD) + ADD
        x["transcription"] = x["transcription"].replace(
            "35 36 Knotts Joseph W M 38 [head] Farmer Indiana",
            "35 36 Knotts Joseph W M 38 [relationship cell BLANK on the paper] Farmer Indiana")
        x["transcription"] = x["transcription"].replace(
            "/ Sue W F 28 Wife",
            "/ [surname a ditto dash, not written] Sue W F 28 Wife")
        x["transcription_note"] = x.get("transcription_note", "") + (
            " RV020/RV021: the row itself now says the relationship cell is blank rather than "
            "leaving '[head]' in the row and correcting it in a trailing note. The surname on "
            "lines 43-47 is a DITTO DASH, not ink. Square brackets in this transcription do "
            "three different jobs - editorial inference, printed column labels, and marks that "
            "ARE on the paper - which is engineering debt 25 and is not fixed here.")
    js("sources.json", s)
    print("source: backwards lead rewritten, Delaware named, six findings folded in")

    ev = jl("events.json")
    for e in ev:
        if e.get("event_id") == "E0331":
            e["confidence"] = "UNVERIFIED"
            e["note"] = e.get("note", "") + (
              " || LOWERED AGAIN, FROM PROBABLE, ON RV021's REASONING. Its words: 'only one of "
              "the three named hypotheses keeps her as ahn 49, and that one needs two "
              "unverified errors in the same 1900 household' - the wife's birth year wrong by "
              "a decade AND Pearl's birth date wrong by about four years, neither cell "
              "re-read. 'A hypothesis that needs two independent unverified errors to hold is "
              "not the odds-on one.' RV021 asked for POSSIBLE; THIS RECORD HAS NO SUCH TIER - "
              "its ladder is CONFIRMED / PROBABLE / UNVERIFIED - and a tier is not invented to "
              "fit a review, so the nearest honest rung below PROBABLE is used and the "
              "reviewer's actual word is recorded here. RV021 ALSO OBJECTED TO THE NAME: this "
              "event is headed 'Susanna Knott(s)' where the page says SUE, three letters, with "
              "the surname supplied only by a ditto dash. The quote is exact; the header is an "
              "identification, and it is the identification that is now graded UNVERIFIED.")
        if e.get("event_id") == "E0330":
            e["note"] = e.get("note", "") + (
              " || RV021 CORRECTED HOW THIS IS PHRASED and the correction is adopted "
              "throughout: the page states the birth state of both parents OF THE HEAD OF "
              "DWELLING 35. Calling them ahn 48's parents, or naming slots 96 and 97, "
              "presupposes the identification C067 has open. The finding stands; the wording "
              "that attached it to a chart position does not.")
    js("events.json", ev)
    print("E0331 -> UNVERIFIED on RV021's reasoning; E0330 wording corrected")

    c = jl("conflicts.json")
    for x in c:
        if x.get("conflict_id") == "C067":
            x["note"] = x.get("note", "") + (
              " || RV021 ADDED TWO MORE HYPOTHESES, BOTH CHEAPER THAN THE THREE ALREADY "
              "LISTED, and observed that a conflict record listing only the other three 'is "
              "not a neutral statement of the problem, it is a statement shaped toward the "
              "1900 read is wrong'. (4) THE 1880 CELL IS THE ERROR: the enumerator wrote 28 "
              "for a woman who was 38. A single-character slip, and the correct value is "
              "sitting on the line directly above in the same column in the same hand - "
              "Joseph, 38. At least as economical as a decade-wide index error, and if true "
              "it reconciles the wife outright. (5) THE NAME PEARL WAS REUSED after an infant "
              "death, which is an ordinary occurrence in this period and would make a Pearl "
              "born about 1877 and a Pearl born December 1880 both real. Neither is "
              "corroboration; both belong on the list. RV021 ALSO SHOWED THE SETTLEMENT PLAN "
              "CANNOT SETTLE IT: re-reading two cells on image 351 resolves the conflict only "
              "if they read DIFFERENTLY, and if they read the same - the likeliest single "
              "outcome - the next session is consumed and nothing has moved. The plan that "
              "actually discriminates is the Delaware search, which can put a second, "
              "independent Joseph on the board or fail to, and either result moves hypothesis "
              "3. ONE NEGATIVE FACT IS NOW ON THE RECORD FOR IT: RV021 read the whole sheet "
              "and there is exactly ONE Knott(s) household on this page of fifty lines.")
            x["resolves_if"] = x.get("resolves_if", "") + (
              " AND, the discriminating search RV021 named: the 1850 and 1860 censuses of Rush "
              "County for a Knott(s) household headed by a DELAWARE-BORN COUPLE with "
              "Indiana-born children, the family having reached Indiana before about mid-1841.")
    js("conflicts.json", c)
    print("C067: two more hypotheses and the discriminating search added")


if __name__ == "__main__":
    main()
