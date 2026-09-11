# -*- coding: utf-8 -*-
"""RT0029 part 2 - source, readings, events, identity blocks and C038 for media 379."""
import json
import os
import sys

WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
sys.path.insert(0, os.path.join(WS, "scratch", "rt26"))
REC = os.path.join(WS, "record")
import crop
import look
from register_rt29 import M379, M351, M352, SRCFILE, CAPTURED, W, H, add_media

GROVER51 = "familysearch:1951-Grover-Knotts-Smith-marriage"


def jload(n):
    return json.load(open(os.path.join(REC, n), encoding="utf-8"))


def jsave(n, d):
    json.dump(d, open(os.path.join(REC, n), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- the readings
EXH_NAME = {
 "same_hand_search": (
   "The three controls put to every reader - empowered, authorized, marriage - are this "
   "same clerk's hand on this same page, and both readers used them as exemplars rather "
   "than as a pass/fail gate: cowork-fable matched the surname's doubled letter against "
   "the rr of the control word 'marriage' and against this writer's own s in 'Susannah' "
   "(a tall pointed loop closing in a bowl, twice the height of the doubled letter) and "
   "excluded a doubled s on that comparison. The facing entries on the same opening - "
   "Wiley x Murray, Smelser x Hinchman, Ayers x Kiser - are the same clerk on the same "
   "day and were available as further exemplars; they were not needed once the surname "
   "had four agreeing votes."),
 "second_instance": (
   "THE SURNAME OCCURS THREE TIMES IN THIS ENTRY in the clerk's hand - in the margin "
   "index, in the body of the licence, and in the minister's return - and TWO of the "
   "three were cut as separate crops and put to two strong readers each. All four blind "
   "readings give Sherry. The third instance (the licence body) is the orchestrator's "
   "read and agrees."),
 "independent_route": (
   "The surname does not depend on these strokes at all. GROVER KNOTTS, a son of this "
   "couple (he is on the 1900 census sheet, image 351, as 'Grover - Son'), stated his "
   "parents on his OWN marriage licence of 17 February 1951 in Wells County as Joseph "
   "Knotts and SUSANNA SHERRY - a different record, a different century, a different "
   "clerk, and already a registered source. Beyond that: a SHERRY household in Rush "
   "County in the 1870 census containing a Susannah of about twenty, and her own later "
   "death record, would each settle it independently."),
}
EXH_DATE = {
 "same_hand_search": (
   "The same clerk wrote the licence date higher in the same entry ('Rushville, this 25th "
   "day of Sept, 1871') and wrote the three neighbouring entries on the same opening, all "
   "of September 1871 - so this hand's 2, 7, 1 and 8 are available in quantity on the page "
   "itself. cowork-opus used exactly that: it matched the year's third figure to the day's "
   "7 by construction, and the year's fourth figure to the 1 of '18'."),
 "second_instance": (
   "The ORDINAL SUFFIX is what does not resolve, not the figure. Both readers gave the day "
   "figure as 27 without reservation and both reported the superscript letters after it as "
   "not verifiable stroke by stroke, reading 'th' by inference from the figure. The same "
   "clerk's ordinal appears on the licence line of this entry ('25th') and on all three "
   "neighbouring entries, so the form is corroborated even where these particular strokes "
   "are not. Nothing in the record turns on the suffix."),
 "independent_route": (
   "The volume is Rush County marriages 1869-1876 and the entry sits between two others "
   "dated September 1871, so the year is fixed by the book irrespective of the figures. "
   "The 1900 census (image 351) independently gives the couple as married 28 years at 15 "
   "June 1900, which computes to a marriage in 1871-72."),
}

READINGS = {
 "RT29-379-index-bride": ([2540, 2404, 570, 104], "Susannah Sherry",
   "THE MARGIN INDEX LINE - the bride's name as the clerk entered it in the book's own "
   "index. Read BLIND by cowork-opus AND cowork-fable, three same-hand single-word "
   "controls each (empowered, authorized, marriage); all controls passed. Both read "
   "Susannah Sherry. cowork-opus traced the terminal descender row by row below the "
   "baseline and showed its two limbs CONVERGE and merge into a single run before leaving "
   "the crop - a closed y-loop, not the two separate strokes of a terminal double-s, which "
   "is the reading it was testing against. cowork-fable named 'Sherrey' as a live "
   "alternative, on the reading that the letter before the descender is an e rather than "
   "part of a flourished y, and declined to settle it on the ink; that alternative is "
   "carried here and not smoothed away. BOTH readers stated that the interior minims of "
   "the GIVEN name are not separable in this hand and that Susanah / Susanna cannot be "
   "excluded on stroke evidence - the form Susannah is taken from the length of the minim "
   "run and from Grover Knotts's 1951 statement of his mother's name, not claimed from "
   "these strokes. CONTEXT LEAK CHECKED AND CLEAN: the five-commit window injected into "
   "every subagent was grepped for Sherry, Susannah, Susanna, Harlan, Tingley, Rushville "
   "and 1871 before dispatch and contained none of them. Both readers disclosed their "
   "context unprompted and neither had the answer.",
   ["m1871-index-second-name"], EXH_NAME),
 "RT29-379-return-bride": ([2565, 3492, 615, 112], "and Susannah Sherry",
   "THE MINISTER'S RETURN - a second, independent instance of the bride's name in the same "
   "entry. Read BLIND by cowork-opus AND cowork-fable, three same-hand single-word controls "
   "each, all passed; both read 'and Susannah Sherry'. cowork-opus measured the surname's "
   "ascender loop at 60 px against the known h-loop of Susannah at 57 px and against the "
   "first-name capital's plain stem at 25 px, and on that measurement - not on impression - "
   "reported an ascender letter standing between the capital and the body of the word, i.e. "
   "Sh- and not a bare capital. It ALSO named the one stroke it would not resolve: whether "
   "the middle is 'rr' or 'nr', which it said differs by a single baseline contact this "
   "scan does not deliver. cowork-fable compared the doubled letter at 8x against this "
   "writer's own s in Susannah and excluded a doubled s on height and bowl. The surname is "
   "recorded as Sherry with both reservations named on it.",
   ["m1871-return-second-name"], EXH_NAME),
 "RT29-379-return-date": ([3270, 3496, 1150, 88], "on the 27th day of September 1871",
   "THE DATE OF THE SOLEMNISATION, from the minister's return. Read BLIND by cowork-opus "
   "AND cowork-fable, three same-hand single-word controls each, all passed; both read 27 "
   "September 1871. cowork-opus measured the hand's slant from a long descender (dx/dy = "
   "-1.16, about 41 degrees), sheared the crop upright, located the pen-drawn fill rule by "
   "its rows and removed it so it could not be mistaken for part of a figure, and then "
   "excluded 0,2,3,4,5,6,8,9 for the year's last figure on the absence of bowl, crossbar "
   "and descender. "
   "** CONTEXT LEAK, AND IT IS THE ORCHESTRATOR'S OWN FAULT: the engine target id is "
   "'m1871-return-date', which contains the four digits 1871. BOTH readers found that "
   "string in the folder path handed to them, both disclosed it unprompted before giving "
   "their answer, and both said in terms that the DAY (27) and the MONTH (September) were "
   "hinted by nothing in their context and are clean blind reads, while the YEAR was "
   "pre-announced to them and must be treated as primed. ** That is section 19's folder-name "
   "leak repeating, committed by the orchestrator in the target id rather than in a commit "
   "message. The day and the month stand as blind readings. The year does NOT rest on these "
   "runs: it is fixed by the volume (Rush County marriages 1869-1876), by the entries "
   "either side of it on the same opening, and by the licence line of this same entry.",
   ["m1871-return-date"], EXH_DATE),
}

# the officiant reading is added only if BOTH strong readers are in (check Q)
OFFICIANT = ("RT29-379-officiant", [3680, 3594, 590, 100], "Samuel D. Harlan",
   "THE MINISTER'S SIGNATURE on the return. Read BLIND with three same-hand single-word "
   "controls, all passed. The middle initial D is given at high confidence. The readers' "
   "own reservations are kept: the ornate first capital is read S partly by elimination "
   "against this writer's own D; the five-minim run of the given name does not separate "
   "into certain letters, so 'Samuel' is a parse and not a stroke-certain fact; and the "
   "surname's final letter is written with underturns, so n and u are formally "
   "indistinguishable and 'Harlan' is the name-final reading of a u-form. Nothing on the "
   "chart depends on this name; it is recorded because a return is only a return if "
   "somebody signed it.",
   ["m1871-officiant"],
   {"same_hand_search": (
      "The three controls are the same clerk on the same page. The signature, however, is "
      "the MINISTER's hand, not the clerk's, and it occurs nowhere else on this opening - "
      "so there is no same-hand exemplar for it on the page, and that is stated rather "
      "than papered over."),
    "second_instance": (
      "The name occurs ONCE in this entry. It does not recur, and no second instance "
      "exists on the page to test it against."),
    "independent_route": (
      "Rush County kept a register of the ministers and justices licensed to solemnise "
      "marriages, and the same officiant signs other returns in this volume; either would "
      "fix the name without these strokes. Nothing in the chart turns on it.")})
