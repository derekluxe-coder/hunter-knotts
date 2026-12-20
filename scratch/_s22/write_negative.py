"""Log the negative for RT0040 - the 1926 certificate names no parents.

WHAT IT DOES AND DOES NOT CLOSE. It closes a ROUTE, not a pair of slots.
`closes_slot` is deliberately null. The document exists, it is the right record
class, and it says in the informant's own words that the answer was not known.
That kills this particular road to slots 124 and 125; it says nothing about
whether some other record can still name those two people, so the slots stay
open and the remaining roads are listed in reopen_when.

WHY IT IS WORTH WRITING DOWN AT ALL. The 18 Sep hand-off recorded that
record/negatives.json "was not written at all" that day, and that the material
for one existed. An unlogged dead end gets walked again: this exact certificate
would otherwise be re-found, re-captured and re-read by the next session that
notices ahn 62 died after 1899.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

P = ROOT / "record" / "negatives.json"
MEDIA = "media/388_1926_death_certificate_Marion_Co_Indianapolis_reg24395.jpg"

negs = json.loads(P.read_text(encoding="utf-8"))
if any(n.get("negative_id") == "N048" for n in negs):
    sys.exit("REFUSE: N048 already exists.")

negs.append({
    "negative_id": "N048",
    "date": "2026-09-18",
    "searched_for": (
        "The PARENTS of ahn 62 (slots 124 and 125) on his own Indiana death "
        "certificate. Route RT0040 named the record class in advance and stated why "
        "it is determinate: an Indiana death certificate after 1899 carries PRINTED "
        "fields for NAME OF FATHER and MAIDEN NAME OF MOTHER, so it names both "
        "parents for the deceased himself. RT0040 also declared its own hypothesis "
        "element openly - the index gave no relatives for this entry and the death "
        "place is a different county from where the chart puts him - so the "
        "identification was to be tested on the certificate itself."),
    "where": (
        "Ancestry collection 60716 ('Indiana, U.S., Death Certificates, 1899-2017'; "
        "originals at the Indiana Archives and Records Administration), searched by "
        "given name and surname with a death year of 1926 +/- 3, and under the "
        "spelling variants Myron, McDermot, MacDermott and Dermott. One primary "
        "record matched the name and the years; it is registered as %s, captured at "
        "its full 2638x2575 (6.79 MP), which the tile descriptor reports as the "
        "holder's own ceiling for this image." % MEDIA),
    "result": "",
    "what_was_found": (
        "THE FOUR PARENTS FIELDS ARE FILLED IN, AND WHAT THEY SAY IS 'Unknown'. "
        "Both required reader families read the parents band blind, one vote each, "
        "uncontrolled, neither knowing what the record hoped for: "
        "cowork-fable (r0548_20260918_173810, CONFIDENCE high) returned 'NAME OF "
        "FATHER=Unknown; BIRTHPLACE OF FATHER=Unknown; MAIDEN NAME OF "
        "MOTHER=Unknown; BIRTHPLACE OF MOTHER=Unknown[,?]'. cowork-opus "
        "(r0548_20260918_173809, CONFIDENCE medium) returned the same four values "
        "with individual letters hedged: 'U[n?]k[n?]o[w?]n' and so on. The two "
        "families agree on the WORD in all four rows; they differ only in how many "
        "of its letters each would commit to. "
        "|| THE LIKELY REASON, and it is on the document: the informant is not a "
        "relative. The informant line names a person at the hospital where the death "
        "occurred. A hospital clerk had no way to know the deceased's parents, and "
        "the form's own printed instruction is to write 'UNKNOWN' rather than guess "
        "- which is exactly what was done. "
        "|| WHAT CORROBORATES THE IDENTIFICATION, listed because the route declared "
        "it untested: the certificate gives a birth date of 2 May 1850 and a death "
        "date of 27 July 1926, matching the years the chart carries; it records the "
        "deceased as WIDOWED, and the record already has his wife dying in 1925; and "
        "although the death occurred in a hospital in another county, the 'Former or "
        "Usual Residence' line and the undertaker's address both name the town the "
        "chart places the family in, and the burial is in a cemetery in that same "
        "part of the state. "
        "|| THE LIMIT ON THAT, STATED RATHER THAN GLOSSED: those corroborating "
        "particulars were read by the ORCHESTRATOR from the whole-page image, not "
        "through the two-family rig. Only the PARENTS band has been certified by two "
        "families. So the identification is good enough to report the route dead and "
        "is NOT good enough to build anything on, and nothing is built on it."),
    "source_ids": [MEDIA],
    "route_id": "RT0040",
    "reopen_when": [
        "A SECOND certificate is found for this man - for instance if the man on this "
        "one turns out to be a different Myra/Myron McDermott, in which case his own "
        "certificate is still unfound and this negative does not apply to it.",
        "His MARRIAGE record is located. Indiana marriage records after 1882 name "
        "both sets of parents, and he married late enough for one to exist. This has "
        "never been searched and it is the strongest remaining road to slots 124/125.",
        "An obituary is found. He died in a city hospital in 1926 but was buried from "
        "his home town, so a local Indiana paper is likely to have carried a notice, "
        "and a notice often names a surviving brother or sister whose own records "
        "carry the parents.",
        "A census household of 1850, 1860 or 1870 containing a boy of this name born "
        "about 1850 is captured. A household is a lead to the parents' own records "
        "and is never by itself proof of parentage.",
        "His children's death certificates are captured. A child's certificate names "
        "this man as a parent, which does not go a generation deeper, but the record "
        "already holds one such certificate for his daughter and it has never been "
        "read for what it says about HIM.",
    ],
    "closes_slot": None,
    "coverage": {
        "kind": "images",
        "unit": "band of %s" % MEDIA,
        "range_declared": ["parents-block"],
        "units": {
            "parents-block": {
                "status": "read",
                "image": MEDIA,
                "roi": [240, 1550, 1220, 440],
                "read_by": [
                    "r0548_20260918_173809 (cowork-opus, status OK, uncontrolled)",
                    "r0548_20260918_173810 (cowork-fable, status OK, uncontrolled)",
                ],
                "evidence_file": "scratch/vision_test/engine/r0548_20260918_173809/transcript.txt",
            }
        },
    },
    "note": (
        "THE RUNS WERE UNCONTROLLED AND THAT IS RECORDED RATHER THAN HIDDEN. Control "
        "cards became optional on 17 Sep 2026; the engine stamps uncontrolled=true "
        "and prints UNCONTROLLED READ. A control was attempted on this page and "
        "abandoned after three tries: at 6.79 MP this scan is the lowest-contrast of "
        "the four certificates captured today and no isolated same-hand word cut "
        "cleanly. That is stated as a property of the scan. "
        "|| WHAT THIS NEGATIVE IS NOT. It does not close slots 124 or 125 and "
        "closes_slot is null. A negative that closes a slot needs two strong readers "
        "on every unit of an enumerated universe; this is one band of one document, "
        "and what it establishes is that THIS ROAD IS DEAD, not that the two people "
        "are unfindable. Four other roads are named in reopen_when and none has been "
        "tried."),
})

write_atomic(P, negs)
print("negatives.json: %d entries; added N048" % len(negs))
