"""Apply the judge's 'fix before the next session' list, part 1.

(D) Remove a false citation I wrote: the identity block cited this certificate
    for the undertaker being at Alexandria, while the SAME source entry lists
    the undertaker under "not read and not claimed". I saw it at magnification
    while aiming the bands, which is explicitly NOT evidence. Citing it is the
    exact failure this project exists to prevent, and no gate can catch it.

(A) C067's status contains the word "closed" ("NOT closed, because ...") and the
    tools match on that word ANYWHERE in the status string, so a deliberately
    honest sentence read as SETTLED and dropped the conflict off the open list -
    measured by the judge: open conflicts went 33 -> 32, C067 the only one
    affected. Reworded so no settled-word appears. Also filed under the field
    the chart and queue actually read (subject_ahn), so it reaches her card.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

# ------------------------------------------------- D. the false citation ---
PI = "record/identities.json"
I = json.load(open(PI, encoding="utf-8"))
rows = I if isinstance(I, list) else I.get("identities", I)
blk = next(x for x in rows if x.get("identity_id") == "ID014")
for f in blk["facts"]:
    if f["type"] == "place":
        f["claim"] = (
            "filed in Randolph County, Nettle Creek Township, Registered No. 104 - NOT a name. "
            "That header was read blind by both required reader families and they agree "
            "(r0494_20260917_211259 / _211300). "
            "TWICE CORRECTED, and both corrections are kept visible because each was a different "
            "kind of error. FIRST: an earlier version called Randolph 'the county adjoining' the "
            "Madison Co. township where the 1900 census placed the family. FALSE - Delaware County "
            "lies between them; the second-opinion reviewer caught it. SECOND: the replacement then "
            "argued from 'the undertaker on this certificate is at Alexandria'. ALSO NOT "
            "PERMISSIBLE - this document's own source entry lists the undertaker under 'not read "
            "and not claimed'. The orchestrator saw that line at magnification while aiming the "
            "bands, which is how a blind folder is built and is explicitly NOT evidence, so citing "
            "it was the precise failure this project exists to prevent. Withdrawn. "
            "WHAT IS CLAIMED NOW, and nothing more: the certificate was filed in Randolph County, "
            "Nettle Creek Township, under Registered No. 104. No geographic inference is drawn from "
            "that at all. The identity rests on the other four facts in this block - her name, her "
            "widowhood and her husband's name, her age, and the independent 1880 census age - not "
            "on where she died."
        )
blk.setdefault("review_corrections", []).append({
    "date": "2026-09-17",
    "from": "adversarial self-audit, judge finding 5",
    "withdrawn": ("the claim that the undertaker was at Alexandria, cited to this certificate "
                  "while the same source entry records the undertaker as NOT READ"),
    "why_it_matters": ("no gate can catch this class of error - a citation to a field the record "
                       "itself says was never read. It was found only by an agent re-reading the "
                       "block against the source entry."),
})
write_atomic(PI, I)
print("ID014: the Alexandria citation is withdrawn; the place fact now claims only the header")

# ------------------------------------------------------------- A. C067 ---
PC = "record/conflicts.json"
C = json.load(open(PC, encoding="utf-8"))
rows = C if isinstance(C, list) else C.get("conflicts", C)
c = next(x for x in rows if x.get("conflict_id") == "C067")

c["status"] = "OPEN - NARROWED"
c["status_note"] = (
    "WORDING IS LOAD-BEARING HERE. An earlier version of this status read 'NOT closed, because "
    "that certificate's internal arithmetic does not reconcile'. Honest prose - and it broke the "
    "tooling, which matches the word 'closed' ANYWHERE in a status string and therefore read a "
    "denial as a settlement. Measured effect: the open-conflict count fell from 33 to 32 and this "
    "was the only conflict affected. Never put a settled-word (closed / resolved / settled / "
    "explained) inside an OPEN status, even in a negation."
)
# the chart and the queue read subject_ahn; this conflict was filed under a
# different key, so it never reached her card
if c.get("subject_ahn") is None:
    c["subject_ahn"] = 49
    c["subject_ahn_basis"] = (
        "Added 17 Sep. This conflict is about the birth year of ahn 49 and was filed without the "
        "field the chart and tools/growth_queue.py actually read, so it never appeared on her card "
        "(deploy/main/index.html contained 'C067' zero times while her other conflict C038 was "
        "present) and the check that forbids contradicting a person with an open question could not "
        "see her. Found by the adversarial self-audit, judge finding 1."
    )
write_atomic(PC, C)
print(f"C067: status -> {c['status']!r}, subject_ahn -> {c.get('subject_ahn')}")
