"""Correct a factual misstatement about a reader's answer, in six places.

WHAT IS WRONG. The 17 Sep closure recorded that on the 1917 certificate's two
parental BIRTHPLACE lines, "cowork-opus will not resolve either and explicitly
refuses to force a place-name onto the strokes", and concluded "Either way the
certificate records ignorance."

WHAT THE LEDGER ACTUALLY SAYS (scratch/vision_test/engine/runs.json,
target in1917-cert104-parents, both runs status OK):

    cowork-opus   r0491_20260917_210754  confidence medium
        'David Sherry / Sout[?] [illegible] / Eliza Sherry / [?]out[?] [illegible]'
    cowork-fable  r0491_20260917_210755  confidence high
        'David Sherry / Dont Know / Eliza Sherry / Dont Know'

cowork-opus did NOT refuse. It read a word beginning "Sout" in the father's box
and "...out..." in the mother's - an ATTEMPTED PLACE NAME, and both are
consistent with "South" (as in South Carolina). So "either way the certificate
records ignorance" is not supported by the evidence: if opus is right, those
boxes name a PLACE, which is the opposite of ignorance and is positive evidence
about David Sherry's origin.

HOW IT HAPPENED, because the cause matters more than the typo. tools/agree.py
carried "dont know" in its list of ways a reader says "I cannot read this". But
the INFORMANT WROTE "Dont Know" on the form, so the family that answered that
had RESOLVED the ink. Scoring it as a refusal collapsed a one-witness
divergence into "both agree it is unreadable". The tool is fixed (a refusal is
the READER talking about itself; words a clerk could have written ON the form
are ink, and ink is a value) and its selftest case that asserted the wrong
answer is corrected in place. This script repairs what reached the record.

WHAT DOES NOT CHANGE, and it is the important part: BOTH families read
'David Sherry' and 'Eliza Sherry' on the two NAME rows, independently and
identically. Slots 98 and 99 rest on the names, not on the birthplaces, and
they stand. Nothing about either parent's origin was claimed then and nothing is
claimed now - that part of the original note was right.

Nothing is deleted. Each passage keeps its original wording and gains the
correction beside it, so the history of the mistake survives.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

CORR = (
    " *** CORRECTED 18 Sep 2026 - THE SENTENCE ABOVE MISREPORTS WHAT cowork-opus DID, and the "
    "misreport is withdrawn. It did NOT refuse and did not decline to name a place. Its verbatim "
    "answer on the ledger (run r0491_20260917_210754, confidence medium) is "
    "'David Sherry / Sout[?] [illegible] / Eliza Sherry / [?]out[?] [illegible]' - i.e. it read a "
    "word BEGINNING 'Sout' in the father's box and '...out...' in the mother's, an ATTEMPTED PLACE "
    "NAME, both consistent with 'South' (as in South Carolina). cowork-fable (confidence high) read "
    "'Dont Know' in both boxes, which is a transcription of what the INFORMANT WROTE. "
    "SO THE CLAIM 'either way the certificate records ignorance' IS WITHDRAWN: it is not supported, "
    "because if opus is right those boxes name a PLACE, which is the opposite of ignorance. "
    "THE HONEST STATE: each birthplace box has ONE WITNESS EACH WAY and is UNSETTLED. Nothing about "
    "either parent's origin is claimed - that part of the original stands. "
    "WHY THE ERROR HAPPENED: tools/agree.py listed 'dont know' as a way a READER says it cannot "
    "read, so a family transcribing the informant's words was scored as declining to read, which "
    "collapsed a one-witness divergence into 'both agree it is unreadable'. The tool is fixed. "
    "OWED, AND CHEAP: read those two boxes blind a third time. If they say 'South Carolina' that is "
    "positive evidence on David Sherry's origin and bears directly on slots 196/197. "
    "UNCHANGED: both families read 'David Sherry' and 'Eliza Sherry' on the NAME rows independently "
    "and identically; ahn 98 and 99 rest on the names and stand."
)

SHORT = (
    " *** CORRECTED 18 Sep 2026: 'opus unresolved/refuses to resolve' is WRONG and is withdrawn. "
    "cowork-opus read 'Sout[?] [illegible]' (father's box) and '[?]out[?] [illegible]' (mother's) - "
    "an attempted PLACE NAME consistent with 'South'; cowork-fable read the informant's written "
    "words 'Dont Know'. ONE WITNESS EACH WAY, UNSETTLED, nothing claimed. See the full correction "
    "on readings.json E0332-parents.note."
)

EDITS = [
    ("record/readings.json", 186, ("note",), CORR),
    ("record/readings.json", 186, ("exhausted", "same_hand_search"), SHORT),
    ("record/events.json", 331, ("basis",), SHORT),
    ("record/persons.json", 145, ("notes", 2), CORR),
    ("record/persons.json", 146, ("notes", 3), SHORT),
    ("record/sources.json", 287, ("transcription_note",), CORR),
]

MARK = "CORRECTED 18 Sep 2026"
by_file = {}
for path, idx, keys, add in EDITS:
    by_file.setdefault(path, []).append((idx, keys, add))

for path, items in by_file.items():
    D = json.load(open(path, encoding="utf-8"))
    changed = 0
    for idx, keys, add in items:
        node = D[idx]
        for k in keys[:-1]:
            node = node[k]
        last = keys[-1]
        cur = node[last]
        if MARK in cur:
            print(f"  {path}[{idx}].{'.'.join(map(str, keys))}: already corrected")
            continue
        # sanity: refuse to touch a passage that is not the one described
        if "Dont Know" not in cur:
            print(f"  !! {path}[{idx}].{'.'.join(map(str, keys))}: "
                  f"does not contain the expected text - SKIPPED, verify by hand")
            continue
        node[last] = cur + add
        changed += 1
        print(f"  {path}[{idx}].{'.'.join(map(str, keys))}: corrected "
              f"({len(cur)} -> {len(node[last])} chars)")
    if changed:
        write_atomic(path, D)
        print(f"  -> wrote {path} ({changed} passage(s))")
print("\ndone. persons_joined.json is derived and regenerates on the next build.")
