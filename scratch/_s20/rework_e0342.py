"""Rework E0342 on the verifier's finding. The reviewer was right.

RV024 (verifier, opus, package PKG036_verifier, decoy E0346 CAUGHT so the
review is VALID) returned DISAGREES on E0342:

    "the document reads 'Probably Carcinoma of Stomach with Secondary'; the
     quote drops the physician's qualifier 'Probably', turning a hedged
     diagnosis into an asserted one."

THAT IS A FAIR CATCH AND IT IS NOT COSMETIC. The quote is presented as the
document's own words. The attending physician hedged his own diagnosis, and a
quote that silently removes his hedge misreports what the certificate says -
the reader of the published card would think the cause was established when
the certifying doctor himself did not.

WHY IT HAPPENED, recorded so it is not repeated: the two blind reader families
split on the qualifier's last letters (cowork-opus 'Probable', cowork-fable
'Probably'), so it was treated as a DISAGREEMENT and moved out of the quote
into the note. That was the wrong call. The families did not disagree about
WHETHER a qualifier is there - both read one - only about its final letters.
Dropping a word that both families saw, because they spelled its ending
differently, understates the document. The house rule is that a disagreement
is recorded VERBATIM, not that the disputed text disappears.

The quote now carries the qualifier with the divergence marked inside it.
Three independent readers have now seen the word: cowork-opus, cowork-fable
and the RV024 verifier; two of the three resolve it as 'Probably'.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

path = "record/events.json"
events = json.loads(open(path, encoding="utf-8").read())
row = next((e for e in events if e.get("event_id") == "E0342"), None)
if row is None:
    raise SystemExit("REFUSED: E0342 not found")

old_quote = row["quote"]
if "Probabl" in old_quote:
    raise SystemExit("REFUSED: E0342 already carries the qualifier - nothing to rework")

row["quote"] = ("FULL NAME: Susan Knotts | The CAUSE OF DEATH was as follows: "
                "Probabl[e/y] Carcinoma of Stomach with Secondary | "
                "Contributory (SECONDARY): Involvement of Liver | "
                "Signed F. E. Keith, M.D.")

row["basis"] = (
    "THE ATTENDING PHYSICIAN'S OWN, EXPLICITLY HEDGED, CAUSE OF DEATH. He wrote "
    "a qualifier before the diagnosis: this certificate does not assert "
    "carcinoma, it records the certifying doctor's probable opinion. That "
    "distinction is the substance of this event and is why the qualifier is "
    "inside the quote rather than described beside it. "
    "Read blind by both required reader families on target "
    "in1917-cert104-physician - cowork-opus and cowork-fable - who agree on the "
    "diagnosis 'Carcinoma of Stomach' and the contributory 'Involvement of "
    "Liver', and who differ only on the qualifier's final letters "
    "(opus 'Probable', fable 'Probably'). A third, independent reader - the "
    "RV024 verifier, working blind from a neutral package and catching its "
    "planted decoy - read 'Probably' from the ink letter by letter. "
    "GRADED PROBABLE. One source; and here the source itself is hedged, so a "
    "higher grade would claim more certainty than the document contains. "
    "WHAT WOULD RAISE IT: nothing on this certificate can. Only another record "
    "of the illness - a physician's or hospital record - could, and none is held.")

row["note"] = (
    "REWORKED 18 Sep 2026 ON A VERIFIER'S DISAGREEMENT, in the session that "
    "registered it. RV024 found the quote had dropped the physician's qualifier "
    "and turned a hedged diagnosis into an asserted one. The reviewer was right "
    "and the event was reworked rather than argued with; the original quote read "
    "'The CAUSE OF DEATH was as follows: Carcinoma of Stomach'. "
    "THE QUALIFIER'S FINAL LETTERS ARE NOT SETTLED and are shown as [e/y] rather "
    "than picked: cowork-opus reads 'Probable', cowork-fable and the RV024 "
    "verifier read 'Probably'. Nothing turns on which it is - the hedge is the "
    "same either way - and the divergence is recorded rather than averaged. "
    "ALSO NOT REGISTERED: the word after 'Stomach with'. cowork-fable and the "
    "verifier read 'Secondary'; cowork-opus will not resolve it. It is inside "
    "the quote as the document's text because two of three readers resolve it, "
    "and nothing is claimed FROM it. "
    "NO DURATION IS REGISTERED: both families report the duration boxes empty or "
    "illegible.")

row["review_corrections"] = [{
    "date": "2026-09-18",
    "from": "RV024 verifier (PKG036_verifier), opus, decoy E0346 caught",
    "withdrawn": ("the quote 'The CAUSE OF DEATH was as follows: Carcinoma of "
                  "Stomach', which omitted the physician's own qualifier"),
    "stands": ("the diagnosis itself, the contributory cause, the certifying "
               "physician, and the PROBABLE grade"),
}]

write_atomic(path, events, indent=1)
print("E0342 reworked.")
print("  quote before: %s" % old_quote)
print("  quote after : %s" % row["quote"])
