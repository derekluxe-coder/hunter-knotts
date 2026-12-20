"""Register the parents of ahn 49 from the certified bands of media/382.

Everything written here comes from a band read BLIND by both reader families
required by record/policy.json, with no control card (controls became optional
17 Sep 2026; every run is recorded uncontrolled=true). Nothing the readers
disputed is claimed - in particular NO DATE OF DEATH, because the two families
disagree about it.
"""
import hashlib
import json
import sys

sys.path.insert(0, "tools")
from atomic_json import write_atomic  # noqa: E402

C382 = "media/382_1917_death_certificate_Randolph_Co_Nettle_Creek_Twp_reg104.jpg"
C381 = "media/381_1880_census_Union_Twp_Rush_Co_Indiana_ED84_page5_dwelling35.jpg"


def pid(seed):
    return "I" + hashlib.md5(seed.encode()).hexdigest()[:10].upper()


FATHER_ID = pid("sherry-david-father-of-ahn49")
MOTHER_ID = pid("sherry-eliza-mother-of-ahn49")

# ---------------------------------------------------------------- persons ---
P = json.load(open("record/persons.json", encoding="utf-8"))
by_ahn = {a: p for p in P for a in (p.get("ahn") or [])}
assert 98 not in by_ahn and 99 not in by_ahn, "slots 98/99 already occupied"
susanna = by_ahn[49]

MAIDEN_CAVEAT = (
    "THE MAIDEN-NAME FIELD CARRIES THE FATHER'S SURNAME, which is the classic "
    "informant error on this form: 'MAIDEN NAME OF MOTHER' reads Eliza Sherry "
    "while 'NAME OF FATHER' reads David Sherry. Both reader families read both "
    "lines independently and agree on both. So the RELATIONSHIP is documented "
    "and the given name Eliza is documented, but her maiden surname is NOT "
    "established by this document - 'Sherry' here is at least as likely to be "
    "her married surname written into the wrong blank. Do not carry Sherry as "
    "her birth surname without a second document."
)

FATHER = {
    "id": FATHER_ID, "ahn": [98], "name": "David Sherry", "living": False,
    "life_string": "? - ?", "life_parsed": None,
    "father_id": None, "mother_id": None,
    "confidence": "CONFIRMED",
    "source_ids": [C382],
    "notes": [
        "FILLED 17 Sep 2026 from a document that names the relationship FOR "
        "HIS DAUGHTER HERSELF: the Indiana State Board of Health certificate of "
        "death for Susan Knotts (Randolph County, Nettle Creek Township, "
        "Registered No. 104), whose printed 'NAME OF FATHER' field reads David "
        "Sherry. Read BLIND by both reader families required by policy - "
        "cowork-opus (r0491_20260917_210754) and cowork-fable "
        "(r0491_20260917_210755) - and both read 'David Sherry'. No control "
        "card was offered; this sheet was measured sheet-wide as unable to "
        "supply one, and controls became optional on Derek's word the same day. "
        "Both runs are recorded uncontrolled=true.",
        "THE READERS' OWN RESERVATION, recorded rather than smoothed: "
        "cowork-opus notes the third letter of the given name is not crisp and "
        "renders almost as 'Darid', while holding that the stroke count supports "
        "David; cowork-fable reads D-a-v-i-d as fully resolved. Both also report "
        "the top edge of the band clips the tall strokes of this line.",
        "HIS BIRTHPLACE IS NOT KNOWN FROM THIS DOCUMENT. The 'BIRTHPLACE OF "
        "FATHER' line is where the two families diverge: cowork-fable reads "
        "'Dont Know', cowork-opus will not resolve it and explicitly refuses to "
        "force a place-name onto the strokes. Either way the certificate records "
        "ignorance, so nothing about his origin is claimed.",
        "THE LEAD THIS CONFIRMS, and it was already in the queue: the growth "
        "queue's route for these slots named an 1860 Jackson Township, Rush "
        "County SHERRY household containing an Eliza Sherry born about 1814, "
        "with Francis M (b. 1840), Miller, Sarah E and Amanda. That household is "
        "now the obvious next capture, and David's absence from it would date his "
        "death before 1860. NOT yet evidence - it has not been captured or read.",
    ],
    "kin_raw": None, "page": None,
}

MOTHER = {
    "id": MOTHER_ID, "ahn": [99], "name": "Eliza [Sherry?]", "living": False,
    "life_string": "? - ?", "life_parsed": None,
    "father_id": None, "mother_id": None,
    "confidence": "CONFIRMED",
    "source_ids": [C382],
    "notes": [
        "FILLED 17 Sep 2026 from a document that names the relationship FOR HER "
        "DAUGHTER HERSELF: the certificate of death for Susan Knotts (Randolph "
        "County, Nettle Creek Township, Registered No. 104), whose printed "
        "'MAIDEN NAME OF MOTHER' field reads Eliza Sherry. Read BLIND by both "
        "required reader families - r0491_20260917_210754 (cowork-opus) and "
        "r0491_20260917_210755 (cowork-fable) - and both read 'Eliza Sherry'. No "
        "control card; both runs recorded uncontrolled=true.",
        MAIDEN_CAVEAT,
        "HER NAME IS SHOWN AS 'Eliza [Sherry?]' for exactly that reason: the "
        "bracket is the record refusing to assert a birth surname it has not "
        "established. The given name carries no such doubt - both families read "
        "E-l-i-z-a with the looped z, independently.",
        "HER BIRTHPLACE IS NOT KNOWN FROM THIS DOCUMENT - same divergence as the "
        "father's line (fable 'Dont Know', opus unresolved).",
        "THE STANDING LEAD: an Eliza Sherry born about 1814 heads a Sherry "
        "household in Jackson Township, Rush County in 1860, which is where ahn "
        "49 was living as a married woman in 1880. Capturing and reading that "
        "sheet is the route to her maiden surname and to her own parents.",
    ],
    "kin_raw": None, "page": None,
}

P.append(FATHER)
P.append(MOTHER)
susanna["father_id"] = FATHER_ID
susanna["mother_id"] = MOTHER_ID
susanna.setdefault("source_ids", [])
if C382 not in susanna["source_ids"]:
    susanna["source_ids"].append(C382)
susanna["notes"].append(
    "17 SEP 2026 - HER PARENTS ARE NAMED, AND HER BIRTH YEAR IS SETTLED AT "
    "ABOUT 1851. Her own death certificate (media/382, Randolph Co., Nettle "
    "Creek Twp, Reg. No. 104) gives NAME OF FATHER David Sherry and MAIDEN NAME "
    "OF MOTHER Eliza Sherry, both read blind by both required reader families. "
    "Her own line reads FULL NAME Susan Knotts, WIDOWED, NAME OF HUSBAND Joseph "
    "Knotts, age 66 years 3 months 16 days. Identity block ID014. "
    "C067 IS SETTLED IN FAVOUR OF 1851: an age of 66 in 1917 and a date-of-birth "
    "field reading April 19 with an overwritten year both put her birth about "
    "1851, matching the 1880 sheet's 'aged 28' (media/381) and CONTRADICTING the "
    "1900 sheet's April 1842 (media/351). "
    "THE DOCUMENT'S OWN ARITHMETIC DOES NOT CLOSE, and that is recorded rather "
    "than hidden: 19 April 1851 to a death in early June 1917 is 66 years 1 "
    "month, not 66 years 3 months 16 days. The year 1851 is what both roads "
    "agree on; the day and month are not reconciled. "
    "NOT CLAIMED FROM THIS DOCUMENT: her date of death, because the two reader "
    "families disagree about it - one reads June 3, the other calls the month "
    "ink-blotted and the day resolvable only as 3[?] or 7[?]."
)
write_atomic("record/persons.json", P)
print(f"persons: ahn 98 {FATHER['name']} ({FATHER_ID}), "
      f"ahn 99 {MOTHER['name']} ({MOTHER_ID}); ahn 49 linked")

# ----------------------------------------------------------------- event ---
E = json.load(open("record/events.json", encoding="utf-8"))
nxt = max(int(e["event_id"][1:]) for e in E if str(e.get("event_id", "")).startswith("E")) + 1
EID = f"E{nxt:04d}"
E.append({
    "event_id": EID,
    "type": "parentage",
    "person_ahn": 49,
    "person_name": "Susanna Knott(s)",
    "date": "1917",
    "date_precision": "year",
    "place": "Nettle Creek Township, Randolph County, Indiana",
    "source_ids": [C382],
    "confidence": "CONFIRMED",
    "identity_id": "ID014",
    "reading_id": "in1917-cert104-parents",
    "engine_targets": ["in1917-cert104-parents", "in1917-cert104-identity",
                       "in1917-cert104-header"],
    "quote": "NAME OF FATHER: David Sherry | MAIDEN NAME OF MOTHER: Eliza Sherry",
    "basis": (
        "Indiana has required statewide death certificates since 1899 and this "
        "form carries PRINTED fields for the father's name and the mother's "
        "maiden name, so the document names both parents FOR THE DECEDENT "
        "HERSELF - which is what CONFIDENCE_POLICY requires for a CONFIRMED link "
        "and what a census or an index can never give. "
        "Both reader families required by policy read the parentage band blind "
        "and independently and agree on both names: r0491_20260917_210754 "
        "(cowork-opus) and r0491_20260917_210755 (cowork-fable). The identity of "
        "the decedent as ahn 49 rests on ID014, whose facts come from two further "
        "bands also read by both families (name, marital status, husband's name, "
        "age; and the county/township/registration header). "
        "NO CONTROL CARD was offered on any band. This sheet was measured "
        "sheet-wide on 17 Sep as unable to supply a control-grade single word, "
        "and control cards became optional on Derek's word the same day; all six "
        "runs are recorded uncontrolled=true and the engine labelled each one "
        "UNCONTROLLED READ. The rigour that remains is the two independent "
        "families, the blind folders, and the verbatim disagreements below. "
        "RECORDED DISAGREEMENTS, none of them on the two names: the parents' "
        "BIRTHPLACE lines (fable 'Dont Know', opus refuses to resolve) and the "
        "DATE OF DEATH (fable 'June 3', opus 'unresolvable - month ink-blotted, "
        "day only 3[?] or 7[?]'). No date of death is claimed. "
        "THE MOTHER'S MAIDEN SURNAME IS NOT ESTABLISHED: the maiden-name field "
        "carries the father's surname, a common informant error, so she is "
        "recorded as 'Eliza [Sherry?]'."
    ),
    "note": (
        "Closes slots 98 and 99. Also settles C067 in favour of a birth about "
        "1851 rather than 1842. The document's own arithmetic does not reconcile "
        "(April 19 1851 to early June 1917 is 66y 1m, not the 66y 3m 16d "
        "written); the YEAR is what both readings agree on."
    ),
})
write_atomic("record/events.json", E)
print(f"event {EID} registered (parentage, CONFIRMED, ahn 49)")
print(f"\nclose with:\n  python tools/queue_ledger.py close --slot 98 --via {EID}"
      f"\n  python tools/queue_ledger.py close --slot 99 --via {EID}")
