"""Append the refutation outcome to every person note that still says it is owed.

The first pass over persons.json matched nothing and said so by staying silent,
which is how a propagation quietly fails. Two shape assumptions were wrong:
`ahn` is stored as a LIST ([98], not 98) and `notes` is a LIST of strings, not a
string. Rather than hard-code ahn again, this matches on the OWED SENTENCE
itself, so every card still carrying it is caught wherever it lives.
"""
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

OWED = "read those two boxes blind a third time"

OUTCOME = (
    " *** THE OWED THIRD READ WAS DONE, 18 Sep 2026, AND THE SOUTH CAROLINA "
    "HYPOTHESIS IS REFUTED. Both required families read the two birthplace boxes "
    "blind at scale 4 on a tight band (reading E0332-parent-birthplaces). WHAT "
    "REFUTES IT IS THE SECOND WORD: cowork-opus reads it 'k[?] n[?] o[?] w', four "
    "letters ending in an unhedged w; cowork-fable resolves it 'Know'. 'Carolina' "
    "is eight letters and ends in a. No reader read a place name in either box, "
    "so NEITHER BOX NAMES A PLACE and nothing here bears on this man's origin. "
    "WHAT IS STILL NOT SETTLED: WORD 1. At scale 4 cowork-opus offers the SAME "
    "alternatives as at scale 2 - the capital D-or-S and the third letter n-or-u, "
    "the very letter separating 'Dont' from 'Sout'. It has NOT withdrawn 'Sout'; "
    "the magnification settled word 2, not word 1. CONSEQUENCE: slots 196 and 197 "
    "gain nothing from this certificate. The live route is the 1860 Jackson "
    "Township, Rush County Sherry household, still never captured.")

path = "record/persons.json"
rows = json.loads(open(path, encoding="utf-8").read())
if isinstance(rows, dict):
    rows = rows["persons"]

hits = 0
for p in rows:
    notes = p.get("notes")
    if isinstance(notes, list):
        for i, n in enumerate(notes):
            if isinstance(n, str) and OWED in n and "REFUTED" not in n:
                notes[i] = n + OUTCOME
                hits += 1
                print("  + ahn %s (%s) notes[%d]" % (p.get("ahn"), p.get("name"), i))
    elif isinstance(notes, str) and OWED in notes and "REFUTED" not in notes:
        p["notes"] = notes + OUTCOME
        hits += 1
        print("  + ahn %s (%s) notes" % (p.get("ahn"), p.get("name")))

if not hits:
    raise SystemExit("REFUSED: no person note carries the owed sentence - either "
                     "it was already propagated or the match is wrong. Not "
                     "writing a file to record nothing.")

write_atomic(path, json.loads(open(path, encoding="utf-8").read())
             if False else rows, indent=1)
print("persons.json: %d note(s) updated" % hits)
