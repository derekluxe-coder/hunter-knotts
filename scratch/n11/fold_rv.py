# -*- coding: utf-8 -*-
"""Fold round 2 of the nativity read and every reviewer finding into the record."""
import json
import os

REC = r"C:\Users\derek\hunter-knotts\record"
M381 = "media/381_1880_census_Union_Twp_Rush_Co_Indiana_ED84_page5_dwelling35.jpg"


def jl(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def js(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"), indent=1,
              ensure_ascii=False)


R2 = (
 " || ROUND 2 SETTLED IT, AND THE SECOND-OPINION REVIEWER IS THE REASON. RV019 (fable) "
 "challenged the round-1 refusal as a FALSE NEGATIVE and gave a reason the record could "
 "check: the abbreviation is narrower BECAUSE IT IS A DIFFERENT WORD, so narrowness is the "
 "evidence that this row does not say Ind - it was being used backwards, as grounds for "
 "saying nothing at all. It also found a same-hand exemplar the orchestrator had missed and "
 "that sits INSIDE THIS VERY PHOTOGRAPH: the FACING LEAF of the same opening carries, on its "
 "own row 5, the same two columns filled by the same enumerator in the same ink. The "
 "orchestrator opened that exemplar beside this row at 6x and the reviewer is right - it "
 "matches letter for letter. THE TARGET WAS THEREFORE RE-ASKED under --new-evidence with ONLY "
 "the two disputed cells in frame at 8x, twice the linear magnification of round 1, controls "
 "unchanged. BOTH STRONG READERS PASSED AND BOTH NOW READ Del. IN BOTH CELLS, and both state "
 "independently that the two cells carry the same word as each other. cowork-opus, which had "
 "refused in round 1, reversed on the strokes and said so - there is nothing here I would "
 "call unresolvable at this magnification. Both argued the capital the same way and against "
 "the same comparandum: this hand's capital O, calibrated on their own Ohio control, is WIDE, "
 "ROUND AND BLUNT-TOPPED, where this capital is narrow and pointed at the apex, crosses low "
 "and exits right. Both reported unprompted that they did NOT carry the reading down from row "
 "43 and that row 43's word is visibly different. BOTH GRADE IT MEDIUM and both name the "
 "capital as the one glyph carrying residual risk. THE ROUND-1 DISPUTE IS KEPT ABOVE, not "
 "deleted: it is the record of how this was settled.")

DELTXT = (
 " || ROUND 2, AND THE DISPUTE IS RESOLVED: both strong readers, re-asked on an 8x crop of "
 "the two cells alone after the second-opinion reviewer challenged the first refusal, now read "
 "Del. in BOTH parents' cells and both state the two cells carry the same word. So THIS PAGE "
 "STATES THE BIRTH STATE OF BOTH OF AHN 48's PARENTS - the first documented content of any "
 "kind for slots 96 and 97. IT STILL DOES NOT FILL THEM: a birth state is not a name, and no "
 "person is entered at either slot. What it does is make the slots searchable - an "
 "Indiana-born farmer whose father AND mother were both born in that state is uncommon in "
 "this county, and it is the key into the 1850 and 1860 censuses of Rush County for a "
 "Knott(s) household headed by parents born there.")

CORR = (
 " || FURTHER REVIEWER CORRECTIONS FOLDED IN: (1) [head] IS NOT ON THE PAPER - the head's "
 "relationship cell is BLANK, as both reviewers found independently; the square brackets were "
 "editorial and the head-ship is an inference from position and from the words Wife and Daug "
 "in the rows beneath. Said here so that nobody who strips brackets reads it as ink. (2) Line "
 "45's father's-birthplace cell reads Indi, four letters with a dotted i, not Ind; both "
 "reviewers read it that way and nothing is claimed from it. (3) The transcription printed the "
 "two disputed cells without the hedge the prose carried - moot now that round 2 has settled "
 "them, but the defect was real and is named.")

C067ADD = (
 " || A THIRD HYPOTHESIS THE RECORD HAD NOT CONSIDERED, from RV019 (second opinion, fable), "
 "and it explains the whole thing without anybody having misread anything: JOSEPH MARRIED "
 "TWICE, and the Sue aged 28 in 1880 is a SECOND WIFE who is not ahn 49 at all. That predicts "
 "exactly what is seen - an 1871 Rush County marriage, a first set of daughters born "
 "1871-1877, and a different woman keeping house in 1880 - and it has a real consequence: ahn "
 "49's line would detach from these four girls. RV019 also found a second inconsistency the "
 "record had missed: a bride born April 1842 would be 38 in June 1880, not 28, so this Sue's "
 "age is inconsistent with the 1871 marriage as well as with the 1900 sheet. AND IT NAMED THE "
 "LARGEST HOLE: no negative search has ever been run for how many Joseph Knott(s) born about "
 "1841-42 in Indiana appear in the 1880 Indiana census. Until that is run, same name, same "
 "decade, same state is not evidence of anything. C067 is therefore re-framed as an open "
 "IDENTITY question with THREE named hypotheses - same couple with a bad 1900 reading; same "
 "man with a second wife; two different Knotts families.")

C067RES = (
 " AND, per RV019: read ALL the children's names and ages on image 351, not only Pearl's - "
 "three daughters named Lela, Cora and Flora in the right birth years would be worth more than "
 "everything in ID013 together, and their absence would be close to fatal; read image 379's "
 "return for the bride's name, the date and the ages, since Lela's birth window sits directly "
 "on top of the 1871 marriage; and RUN THE NEGATIVE SEARCH for other Joseph Knott(s) of this "
 "age in Indiana in 1880.")

E0330ADD = (
 " || THE PARENTS' BIRTHPLACE CELLS OF THIS ROW ARE NOW READ: both strong readers, on an 8x "
 "re-ask, give Del. in both. That is the first documented content for slots 96/97 and it is a "
 "STATE, NOT A NAME - neither slot is filled and no person is entered at either. See reading "
 "RT31-381-r42-parents-birthplace.")

OLD_T = ("[The two parents' cells on Joseph's line are recorded as the abbreviation the paper "
         "carries; they are DISPUTED between the two strong readers and nothing is claimed "
         "from them - see the reading.]")
NEW_T = ("[The two parents' cells on Joseph's line read 'Del.' - DISPUTED in round 1 and AGREED "
         "by both strong readers in round 2 at 8x. The head's relationship cell is BLANK on the "
         "paper; '[head]' above is editorial. Line 45's father cell reads 'Indi'.]")


def main():
    rows = jl("readings.json")
    n = 0
    for r in rows:
        if r.get("reading_id") == "RT31-381-r42-parents-birthplace":
            r["text_read"] = "Indiana | Del. | Del."
            r["note"] = r["note"] + R2
            ex = r.get("exhausted", {})
            ex["independent_route"] = ex.get("independent_route", "") + (
              " ROUND 2 RESOLVED THE READING, so this block is history rather than an open "
              "debt; the 1900 census of Monroe Township (image 351) remains the corroborating "
              "route and is still owed, because one page is one witness.")
            r["exhausted"] = ex
            n += 1
    js("readings.json", rows)
    print("reading updated to the round-2 agreed text:", n)

    s = jl("sources.json")
    for x in s:
        if x.get("id") == M381:
            x["caption"] = x["caption"] + DELTXT + CORR
            x["transcription"] = x["transcription"].replace(OLD_T, NEW_T)
    js("sources.json", s)
    print("source caption + transcription updated")

    ev = jl("events.json")
    for e in ev:
        if e.get("event_id") in ("E0329", "E0330"):
            e["quote"] = e["quote"].replace("[head] Farmer", "[relationship cell BLANK] Farmer")
        if e.get("event_id") == "E0330":
            e["note"] = e.get("note", "") + E0330ADD
    js("events.json", ev)
    print("events: quotes corrected, Delaware finding noted")

    c = jl("conflicts.json")
    for x in c:
        if x.get("conflict_id") == "C067":
            x["note"] = x.get("note", "") + C067ADD
            x["resolves_if"] = x.get("resolves_if", "") + C067RES
    js("conflicts.json", c)
    print("C067 re-framed with the three hypotheses")


if __name__ == "__main__":
    main()
