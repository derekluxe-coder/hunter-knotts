"""Write the exhaustion records check T demands for the seven disputed readings.

THE GATE IS RIGHT AND IT CAUGHT SOMETHING REAL. A dispute is a claim that the
evidence does not settle a word, and that claim has to survive a search first -
otherwise "the readers disagreed" quietly becomes a resting place instead of a
finding. Six of these seven readings ARE the product of such a search (the
informant-signature exemplars were cut precisely to settle the disputed
surnames), but I never wrote the search down in the field the gate reads. The
seventh is a mixed case and is treated differently below.

Every block below states what was actually done, including where the search
FAILED, and none of them claims more than was tried.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

P = ROOT / "record" / "readings.json"

SAME_HAND_386 = (
    "SEARCHED, AND THE SEARCH IS WHY THESE CROPS EXIST. The disputed surname "
    "appears a second time on this same certificate in the same clerk's hand - the "
    "INFORMANT signature at the foot of the page - so that cell was cut and staged "
    "as its own blind target (HUT386-informant-cell) with both reader families on "
    "it, specifically to settle the father's line. Two further same-hand words on "
    "the same sheet were cut and looked at by the orchestrator at 5x while aiming: "
    "the decedent's own surname on the FULL NAME line and the spouse's surname on "
    "the NAME OF HUSBAND OR WIFE line. NO OTHER PAGE IN THIS HAND HAS BEEN "
    "SEARCHED: the certificate's neighbour, record 269 (media/387), is the same "
    "clerk on the same day and its own surnames are a further untried exemplar set."
)
SECOND_386 = (
    "YES, AND IT DID NOT SETTLE IT. The surname occurs at least four times on this "
    "sheet - FULL NAME, NAME OF HUSBAND OR WIFE, NAME OF FATHER, and the INFORMANT "
    "signature. The informant instance was read blind by both families and came "
    "back unresolvable to one and as a form the other could not match to the "
    "father's line. So a second instance exists, was read, and the dispute "
    "survives it."
)
INDEP_386 = (
    "NOT YET WORKED, AND NAMED SO IT IS NOT MISTAKEN FOR ABSENT. The underlying "
    "question - who were this man's parents - does not depend on resolving this "
    "word from this sheet. Three independent routes exist and none has been "
    "attempted: his marriage record (Delaware County index book C5 p.175 is cited "
    "in the record but the RETURN has never been captured, and an Indiana return "
    "may name parents); a census household of the 1840s-1860s containing him as a "
    "child; and the Muncie / Delaware County newspapers of 17-25 March 1906, which "
    "an independent check this session showed carried news of this household's "
    "deaths."
)

SAME_HAND_387 = (
    "SEARCHED, AND IT IS WHY THESE CROPS EXIST. The disputed surname appears again "
    "on this same sheet in the same hand - the INFORMANT signature - and that cell "
    "was cut and staged as its own blind target (GAR387-informant-cell) with both "
    "reader families on it. The orchestrator also cut and looked at the FULL NAME "
    "and NAME OF HUSBAND OR WIFE lines at 5x while aiming. UNTRIED: the neighbour "
    "certificate media/386, written by the same clerk on the same day, whose own "
    "name lines would give further exemplars of these letterforms."
)
SECOND_387 = (
    "YES, AND IT ARGUES AGAINST ITSELF. The informant signature was read blind by "
    "both families and BOTH returned a form ending -man (Gosman / Gorman / "
    "Go[?]man), which does NOT match the father's line stem Gome. Two readings: "
    "either the informant does not share the surname at all - quite possible, since "
    "an informant need not be a relative - or one of the two cells is being "
    "misread. Because that cannot be decided from the page, THE EXEMPLAR CANNOT "
    "SETTLE THE FATHER'S LINE and the dispute survives the search."
)
INDEP_387 = (
    "NOT YET WORKED, AND LISTED IN CONFLICT C068's resolves_if. The underlying "
    "question - her maiden surname, and her father's identity - has at least four "
    "routes that do not depend on this word: her 1868 Delaware County marriage "
    "return (indexed at book C5 p.175, never captured); a census household of the "
    "1850s-1860s; her father's own record once a name is fixed; and the Muncie "
    "papers of 17-25 March 1906. None attempted."
)

BLOCKS = {
    "HUT386-father-cell": (SAME_HAND_386, SECOND_386, INDEP_386),
    "HUT386-mother-cell": (
        SAME_HAND_386,
        "NO SECOND INSTANCE OF THE MOTHER'S MAIDEN SURNAME EXISTS ON THIS SHEET, "
        "and that is the honest answer rather than a search not done. A death "
        "certificate names the mother's maiden name once. The informant signature "
        "was read as a possible relative's surname and does not match it. So there "
        "is nothing on this page to check the word against.",
        INDEP_386),
    "HUT386-informant-cell": (
        SAME_HAND_386,
        "THIS READING IS ITSELF THE SECOND-INSTANCE SEARCH for the father's line, "
        "and it failed: one family could not resolve the signature at all and the "
        "other returned a form that does not match the father's row. Recorded as a "
        "technique TRIED AND UNHELPFUL on this document, so the next session does "
        "not spend a sitting repeating it.",
        INDEP_386),
    "GAR387-father-cell": (SAME_HAND_387, SECOND_387, INDEP_387),
    "GAR387-mother-cell": (
        SAME_HAND_387,
        "NO SECOND INSTANCE ON THIS SHEET - a certificate states a mother's maiden "
        "name once. WORSE, AND STATED PLAINLY: this field appears to end in the "
        "same stem as the FATHER's line, which is the classic informant error "
        "already documented on media/382, where a mother's maiden-name blank was "
        "filled with her husband's surname. So even a fully resolved reading here "
        "would establish what the informant wrote, not her birth name.",
        INDEP_387),
    "GAR387-informant-cell": (
        SAME_HAND_387,
        "THIS READING IS ITSELF THE SECOND-INSTANCE SEARCH, and its result is the "
        "finding: both families read a form ending -man, which does not match the "
        "father's line stem Gome. The exemplar route is therefore exhausted on this "
        "document and is recorded as tried and unhelpful.",
        INDEP_387),
    "E0345-parents": (
        "SEARCHED AND LARGELY UNNECESSARY, and the distinction matters. The "
        "load-bearing words on this band - the father's name and both mother's rows "
        "- were read by BOTH families WITHOUT A SINGLE HEDGED LETTER, and it is "
        "only the peripheral words (the father's birthplace and the informant's "
        "given name) that carry brackets. Same-hand comparison was available and "
        "used by the orchestrator at 5x while aiming: the informant's surname on "
        "this sheet is the surname of the decedent's first husband and is already "
        "on the chart, which is what identified him as her son.",
        "YES, FOR THE ONE WORD THAT MATTERS. The informant's surname appears both "
        "in his signature and, independently, on the chart as the decedent's "
        "married name from her first marriage - the two agree, which is what fixed "
        "the identification. The FATHER'S BIRTHPLACE ('Ireland') occurs only once "
        "and has no second instance on the page; each family hedged a different "
        "letter of it and neither offered a competing word, so it is carried as "
        "read and nothing rests on it.",
        "AVAILABLE AND UNWORKED, and it does not block this event: the parentage "
        "itself is not in dispute - both families read 'James Ray' unhedged. What "
        "remains open is the mother (see negative N049, five routes listed) and the "
        "father's Irish origin, for which an Indiana naturalisation record is the "
        "obvious independent route and has never been searched."),
}

rs = json.loads(P.read_text(encoding="utf-8"))
n = 0
for r in rs:
    b = BLOCKS.get(r.get("reading_id"))
    if not b:
        continue
    if r.get("exhausted"):
        print("SKIP (already has one):", r["reading_id"])
        continue
    r["exhausted"] = {"same_hand_search": b[0], "second_instance": b[1],
                      "independent_route": b[2]}
    n += 1
    print("exhaustion record written:", r["reading_id"])
write_atomic(P, rs)
print("\n%d reading(s) updated" % n)
