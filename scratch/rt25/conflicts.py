# -*- coding: utf-8 -*-
"""C051 gains a third position; C066 records what four sessions of reads have
established about the 1900 Knotts sheet - and what they have established is
that the IMAGE, not the method, is the blocker."""
import json
import os

REC = r"C:\Users\derek\hunter-knotts\record"
M378 = "media/378_1907_Indiana_death_certificate_3536_Henry_O_Moore_New_Albany_Floyd.jpg"
M351 = "media/351_1900_census_Monroe_Twp_Madison_IN_sheet8B_Knotts_hh160.jpg"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


cf = jload("conflicts.json")
for c in cf:
    if c.get("conflict_id") == "C051":
        c.setdefault("positions", []).append({
            "claim": "Ireland",
            "type": "a second child's death certificate, blind-read",
            "support": ("Henry O. Moore's own 1907 New Albany certificate (image 378) "
                        "gives BIRTHPLACE OF FATHER as IRELAND. Read blind by cowork-opus "
                        "and cowork-fable, controls passed, both agreeing; cowork-fable at "
                        "high confidence, excluding Iceland (position 3 is a shouldered r, "
                        "not an open-bowl c) and Cleveland (only six minim-groups after "
                        "the capital) by letter count before it would accept a familiar "
                        "word, and cowork-opus matching six of the seven letters against "
                        "this clerk's own control forms. The informant was Henry's widow "
                        "Amelia - a daughter-in-law, one step further from James than "
                        "Mattie's informant was.")})
        c.setdefault("evidence", []).append(M378)
        c["note"] = (str(c.get("note") or "") +
            " || 10 SEP 2026: A THIRD COUNTRY. Two of James W. Moore's children left death "
            "certificates fifteen years apart and they do not agree - ENGLAND on Mattie's "
            "(1922, image 321), IRELAND on Henry's (1907, image 378) - and the family prose "
            "says Prince Edward Island. Neither certificate is weaker than the other and "
            "nothing is adopted. WORTH NOTING: William H. Stephens of the same town and the "
            "same years carries exactly the same England/Ireland split (C061). The route "
            "that would settle it is a record James made himself - a naturalization in the "
            "Floyd County court, or the 1850/1860/1870 census of New Albany, where the "
            "nativity column is filled in for him and not for a child remembering him.")
        c["resolves_if"] = (str(c.get("resolves_if") or "") +
            " Now also: a record in which JAMES HIMSELF states his birthplace - a Floyd "
            "County naturalization, or his own line in the 1850-1870 New Albany census.")

assert not any(c.get("conflict_id") == "C066" for c in cf)
cf.append({
    "conflict_id": "C066", "status": "OPEN", "severity": "medium",
    "subject_ahn": 48, "subject_name": "Joseph Knott(s)",
    "question": ("Is the third person in Joseph Knott(s)'s 1900 household - entered under "
                 "a ditto surname as 'Pearl W' - his MOTHER, as Ancestry's index says, or "
                 "his DAUGHTER? If she is his mother the sheet names ahn 97; if she is his "
                 "daughter it names nobody new."),
    "positions": [
        {"claim": "his mother, i.e. ahn 97",
         "type": "the collection's index",
         "support": ("Ancestry's index of this sheet calls the household's third person "
                     "'P. Knotts, MOTHER', and the record's own earlier prose repeated it. "
                     "That is where the hope of naming ahn 97 from this page came from.")},
        {"claim": "his daughter, and the sheet names nobody new",
         "type": "a blind reading, a second index, and an earlier census",
         "support": ("(a) A blind reading of the relation cell by cowork-fable, ALL THREE "
                     "same-sheet controls passed (Head, Wife, Farmer), reads DAUGHTER at "
                     "medium confidence, arguing the g-descender, the h-arch, the flying "
                     "t-crossbar and the -er finish, and excluding Head, Wife, Son, Niece, "
                     "Boarder, Servant, Mother, Brother and Sister on stroke evidence. "
                     "(b) FamilySearch's index of the same sheet lists Pearl among the "
                     "CHILDREN. (c) The 1880 census of Union Township, RUSH COUNTY, "
                     "Indiana has Joseph Knotts with wife Sue and children PEARL, Lela F., "
                     "Flora and Cora - the same Pearl, twenty years earlier, as a child.")}],
    "evidence": [M351],
    "resolves_if": ("A SECOND STRONG READER ON A BETTER IMAGE. This is not a method "
                    "problem and it is no longer an untried question: four sessions have "
                    "now put readers at this cell (6 Sep x4, void by construction on "
                    "unpadded controls; 10 Sep x2, with padded, hand-proved, same-sheet "
                    "controls). On the 10 Sep pass cowork-opus could not read even the "
                    "CONTROLS - it measured the crops and reported that this sheet's "
                    "writing carries an x-height of only 11-17 native pixels and that its "
                    "ink sits 10-30 grey levels below the paper while the printed rules "
                    "reach 0, so the down-strokes that carry letter identity have dropped "
                    "out of the scan altogether. THE IMAGE IS THE BLOCKER. The route is "
                    "another copy of the same page: FamilySearch's own scan of the 1900 "
                    "Monroe Township schedule, or the NARA T623 roll, either of which may "
                    "carry more of the ink than Ancestry's."),
    "note": ("Nothing is written to the chart from any of this. The weight of the evidence "
             "is clearly on DAUGHTER - one passing blind reader, a second index and an "
             "1880 census that has Pearl as a child - which means slots 96/97 do NOT get "
             "filled from this page and the route for them is Joseph's own death record. "
             "The value of recording it is that the next session does not spend a fifth "
             "sitting on a cell whose ink is not there."),
    "opened": "2026-09-10"})
jsave("conflicts.json", cf)
print("conflicts.json: C051 gained the Ireland position; +C066")
