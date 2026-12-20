"""Fix the three things I said I doubted, rather than leaving them as caveats.

1. The mother is graded CONFIRMED while her surname is bracketed. CONFIRMED
   describes the LINK, not the name, and nothing in the record said so - a
   reader could fairly take "CONFIRMED" to mean her name was established. An
   explicit name_status now says otherwise in the record itself.
2. The control-card policy said controls are optional and did NOT say where
   dropping one is genuinely risky. The risk is not "hard handwriting" in the
   abstract; it is that two readers can agree on the same plausible-but-wrong
   word, and a control was the only thing testing whether a reader could read
   that hand AT ALL. Named, with the conditions that make agreement weaker.
3. policy.json promised a concluded slot is "rendered distinctly". That is
   UNVERIFIED: no graded conclusion exists, the front page carries no CSS rule
   for a probable class, and the promise has never been tested. The wording is
   corrected to what is true and the work is recorded as owed.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

# ------------------------------------------------- 1. the mother's name ---
P = "record/persons.json"
PS = json.load(open(P, encoding="utf-8"))
mum = next(x for x in PS if 99 in (x.get("ahn") or []))
mum["name_status"] = (
    "GIVEN NAME DOCUMENTED, SURNAME NOT ESTABLISHED. The confidence grade "
    "CONFIRMED on this record describes the RELATIONSHIP - a document names her "
    "as the decedent's mother, for the decedent herself - and NOT the name. The "
    "'MAIDEN NAME OF MOTHER' row carries the FATHER'S surname, which is the "
    "classic informant error on this form, so 'Sherry' may well be her married "
    "surname written into the wrong blank. Both required reader families read "
    "the row independently and agree on what is WRITTEN; that is not the same as "
    "establishing what her birth surname WAS. The bracket in 'Eliza [Sherry?]' "
    "is the record refusing to assert it. Do not drop the bracket, and do not "
    "search for her parents under Sherry as though it were settled, until a "
    "second document gives her maiden name - the 1860 Jackson Twp, Rush Co. "
    "Sherry household is the obvious test."
)
write_atomic(P, PS)
print("ahn 99: name_status recorded - CONFIRMED is the link, not the name")

# --------------------------------------- 2 and 3. the policy corrections ---
PP = "record/policy.json"
POL = json.load(open(PP, encoding="utf-8"))

POL["readers"]["control_cards"]["where_agreement_is_weaker"] = (
    "THE RISK THIS CHANGE ACCEPTS, NAMED SO NO SESSION HAS TO REDISCOVER IT. A "
    "control card was the only mechanism that tested whether a reader could read "
    "a given hand AT ALL. Without one, the whole weight falls on the two "
    "families AGREEING - and two readers can agree on the same "
    "plausible-but-wrong word. Agreement is therefore WEAKEST, and a control "
    "should still be cut if the page can supply one, when: "
    "(a) the script is not English cursive - 18th-century German Kurrent above "
    "all, where the corpus's own history is of readers converging on familiar "
    "names; "
    "(b) the two families have previously DISPUTED this same hand, which is "
    "evidence the hand defeats at least one of them; "
    "(c) the target is a NAME with no printed label fixing its role, so context "
    "cannot corroborate the reading; "
    "(d) the reading would carry a CONFIRMED link on a single source. "
    "WHAT MAKES AN UNCONTROLLED READ SAFE ENOUGH, and it is not nothing: the "
    "printed form labels fix what each value MEANS, the two families must agree "
    "with disagreements recorded verbatim, and check O independently requires "
    "BOTH a verifier and a second-opinion review for any CONFIRMED link - each "
    "carrying a planted decoy that a reviewer must catch or be voided. On 17 Sep "
    "those two reviews caught three real defects the blind reads had not, so "
    "that backstop is doing work, not decorating."
)

POL["closures"]["CONCLUDED"] = (
    "a GRADED CONCLUSION (GC...) - a written argument citing at least two "
    "registered documents, naming at least one excluded alternative with its "
    "reason, and stating what would overturn it. Graded PROBABLE, never "
    "CONFIRMED; withdrawable. tools/conclude.py owns the definition and refuses "
    "every thin path; tools/queue_ledger.py re-validates it at the moment of "
    "closing so a conclusion cannot be weakened after the slot has shut."
)
POL["closures"]["CONCLUDED_untested"] = (
    "HONEST STATUS AS OF 17 SEP: no graded conclusion has ever been written and "
    "none has ever closed a slot. Its refusal paths are break-tested (ten of "
    "them) and the ledger's close-time validation is break-tested (eight cases), "
    "but the end-to-end path has NOT been exercised. An earlier draft of this "
    "policy also promised a concluded slot would be 'rendered distinctly' on the "
    "chart: THAT PROMISE IS WITHDRAWN AS UNVERIFIED - the front page carries no "
    "style rule distinguishing a probable ancestor, so a PROBABLE person "
    "currently looks like any other. OWED, and cheap: give the renderer a visible "
    "mark for PROBABLE before the first conclusion is published, or the chart "
    "will assert more confidence than the record holds. Until then, prefer FILLED "
    "from a document where one exists - a conclusion is for the four slots in "
    "five where no such document does."
)
write_atomic(PP, POL)
print("policy.json: control-card risk named; the 'rendered distinctly' promise withdrawn as unverified")
