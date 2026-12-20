"""Fill slot 122 from media/389, and log why slot 123 cannot be filled from it.

WHAT THE DOCUMENT GIVES AND WITHHOLDS, IN ITS OWN WORDS. Both required reader
families, blind, one vote each, read the parents block and agree UNHEDGED that
the father's line reads "James Ray" and that BOTH mother's lines read "Unknown".
So one slot fills from a document and the other is closed to this route by the
informant's own admission of ignorance. Both outcomes are registered.

WHY THIS IS HER, and it does not rest on the name. The INFORMANT is **Herman
Hatton of Alexandria, Ind.** - who is already on the chart at ahn 30 as HER SON
by her first husband. Her own son reported her death. Beside that: the husband
named is Cloud Chapman, matching the chart's note that she remarried a Chapman
after her first husband died in 1919; and her father's surname is Ray, which is
the maiden surname the chart has always carried for her.

A CONTRADICTION ON THE SAME SHEET, RECORDED RATHER THAN SMOOTHED. The stated
date of birth and the stated age do not agree, and neither agrees with the
chart:
    stated DATE OF BIRTH  : Jan. 6, 1864  (cowork-fable unhedged; cowork-opus "[1?]864")
    stated AGE            : 71 years 6 months 21 days  (both families, unhedged)
    date of death         : 27 July 1933
  71y 6m 21d counted back from 27 Jul 1933 lands on 6 Jan 1862 - not 1864.
  The Ancestry index and the chart both say 1861, which matches neither.
**SO NO BIRTH DATE IS REGISTERED FROM THIS DOCUMENT.** Only the parentage is,
because the parentage is what two families read without hedging. A later session
must not lift 1864 out of the quote as though it were settled.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from atomic_json import write_atomic  # noqa: E402

REC = ROOT / "record"
MID = "media/389_1933_death_certificate_Delaware_Co_Harrison_Twp_reg20238.jpg"
SHA = "af7fc49cb1c27650"
W, H = 2567, 2427
EVENT, IDENT = "E0345", "ID016"
SRCL = [MID]


def frac(r):
    x, y, rw, rh = r
    return [x / W, y / H, (x + rw) / W, (y + rh) / H]


runs = json.loads((ROOT / "scratch" / "vision_test" / "engine" / "runs.json").read_text(encoding="utf-8"))
runs = runs["runs"] if isinstance(runs, dict) and "runs" in runs else runs


def reads(tid):
    return [(r.get("reader"), (r.get("answer") or "").strip(), r.get("run_id"),
             (r.get("target_spec") or {}).get("region"), (r.get("target_spec") or {}).get("scale"))
            for r in runs if (r.get("target_id") or r.get("id")) == tid and r.get("status") == "OK"]


# --------------------------------------------------------------- readings
readings = json.loads((REC / "readings.json").read_text(encoding="utf-8"))
have = {r["reading_id"] for r in readings}
for tid, rid, summary in [
    ("RAY389-parents", EVENT + "-parents",
     "NAME (father) = James Ray [both families, UNHEDGED] | BIRTHPLACE OF FATHER = "
     "Ireland [cowork-opus 'Ire[l?]an[d?]', cowork-fable 'I[r?l?]elan[d?]'] | MAIDEN "
     "NAME (mother) = Unknown [both families] | BIRTHPLACE OF MOTHER = Unknown [both "
     "families] | INFORMANT = Herman Hatton [surname unhedged by both; given name "
     "hedged by both] | (Address) = Alexandria Ind. [both families]"),
    ("RAY389-ident", EVENT + "-identity",
     "FULL NAME = Mattie Chapman [both, unhedged] | Residence = R.R. #3 Gaston, "
     "Indiana [both] | SEX = Female | COLOR = White | Married | NAME OF HUSBAND OR "
     "WIFE = Cloud Chapman [cowork-opus 'C[l?]o[u?a?]d Chapman', cowork-fable "
     "'Clo[u?]d Cha[p?]man'] | DATE OF BIRTH = Jan. 6 1864 [cowork-fable unhedged; "
     "cowork-opus '[1?]864'] | AGE = 71 years 6 months 21 days [both, unhedged]"),
]:
    if rid in have:
        print("SKIP reading", rid)
        continue
    rr = reads(tid)
    if len(rr) < 2:
        sys.exit("REFUSE: %s has %d passing read(s), need both families" % (tid, len(rr)))
    readings.append({
        "reading_id": rid,
        "image": MID,
        "image_sha256": SHA,
        "box_fractional": frac(rr[0][3]),
        "scale": rr[0][4],
        "hand": "handwritten",
        "text_read": summary,
        "note": ("Both required reader families, blind, one vote each, UNCONTROLLED "
                 "(recorded uncontrolled=true; the control-delivery defect was not yet "
                 "repaired when these ran). VERBATIM, nothing dropped: "
                 + " || ".join("[%s, run %s] %s" % (rd, run, ans) for rd, ans, run, _, _ in rr)
                 + " || THE TWO FAMILIES DO NOT CONTRADICT EACH OTHER ANYWHERE ON THIS "
                   "BAND. Where one hedged a letter the other resolved it, and no reader "
                   "offered a competing word."),
    })
    print("registered reading:", rid)
write_atomic(REC / "readings.json", readings)

# --------------------------------------------------------------- identity
ids = json.loads((REC / "identities.json").read_text(encoding="utf-8"))
if not any(i.get("identity_id") == IDENT for i in ids):
    ids.append({
        "identity_id": IDENT,
        "person_ahn": 61,
        "source_ids": SRCL,
        "facts": [
            {"type": "relationship",
             "claim": "THE DECISIVE TIE, and it is not a name match: the INFORMANT is Herman Hatton of Alexandria, Ind. - already on the chart at ahn 30 as HER SON by her first husband. Her own son reported her death",
             "from": SRCL},
            {"type": "relationship",
             "claim": "NAME OF HUSBAND OR WIFE reads Cloud Chapman, matching the record's existing note that she remarried a Chapman after her first husband died in 1919 - which is also why she was not findable under either of the surnames the chart carries",
             "from": SRCL},
            {"type": "relationship",
             "claim": "her father's surname on this certificate is Ray - the maiden surname the chart has always carried for her - so the document's own parent line corroborates the name she is filed under",
             "from": SRCL},
            {"type": "name",
             "claim": "FULL NAME reads Mattie Chapman: the given name the chart carries, under the remarried surname",
             "from": SRCL},
            {"type": "place",
             "claim": "filed at Delaware County, Harrison Township, Registered No. 20238, Local No. 100289, 1933; residence R.R. #3 Gaston, Indiana - NOT a name",
             "from": SRCL},
            {"type": "date",
             "claim": "died 27 July 1933, matching the year the chart carries for her - NOT a name",
             "from": SRCL},
            {"type": "other",
             "claim": "AGE reads 71 years 6 months 21 days - NOT a name. SEE THE CAVEAT: counted back from 27 Jul 1933 this lands on 6 Jan 1862, while the certificate's own DATE OF BIRTH line reads Jan. 6 1864 and the chart says 1861. The document contradicts itself and no birth date is registered from it",
             "from": SRCL},
        ],
        "note": ("THE IDENTIFICATION IS STRONGER THAN USUAL AND THE BIRTH DATA IS WEAKER "
                 "THAN USUAL, and both are stated rather than averaged. Strong: a son "
                 "already on the chart signed as informant, and the second husband's "
                 "surname matches a note the record wrote before this document was "
                 "found. Weak: the sheet's stated date of birth and stated age disagree "
                 "with each other by two years, and the chart's own year agrees with "
                 "neither. The parentage does not depend on any of the three, which is "
                 "why the parentage is registered and the birth date is not."),
    })
    write_atomic(REC / "identities.json", ids)
    print("identities.json: added", IDENT)

# --------------------------------------------------------------- person + link
persons = json.loads((REC / "persons.json").read_text(encoding="utf-8"))
have_ahn = {int(a) for p in persons for a in (p.get("ahn") or [])}
if 122 in have_ahn:
    print("SKIP: slot 122 already occupied")
else:
    child = next(p for p in persons if 61 in [int(a) for a in (p.get("ahn") or [])])
    pid = "I" + hashlib.sha256(b"hk:James Ray|122").hexdigest()[:10].upper()
    persons.append({
        "id": pid, "ahn": [122], "name": "James Ray", "living": False,
        "life_string": "? - ?", "life_parsed": None,
        "father_id": None, "mother_id": None,
        "confidence": "CONFIRMED", "source_ids": SRCL,
        "notes": [
            "FILLED 18 Sep 2026 from a document that names the relationship FOR HIS "
            "DAUGHTER HERSELF: the Indiana State Board of Health certificate of death "
            "for Mattie Chapman (Delaware County, Harrison Township, Registered No. "
            "20238, filed August 1933), whose printed FATHER / NAME row reads James "
            "Ray. Read blind by both required reader families, one vote each, and "
            "BOTH RESOLVED THE NAME WITHOUT A SINGLE HEDGED LETTER.",
            "HIS BIRTHPLACE IS ON THE DOCUMENT AND IS THE MOST INTERESTING THING ON "
            "IT: the FATHER / BIRTHPLACE row reads IRELAND. cowork-opus gives "
            "'Ire[l?]an[d?]' and cowork-fable 'I[r?l?]elan[d?]' - each hedges a "
            "different letter, neither offers a competing word. If it holds, this is "
            "the first Irish origin on this branch of the chart and it makes the "
            "search for HIS parents a search in Irish records, not Indiana ones.",
            "HIS WIFE IS NOT NAMED BY THIS DOCUMENT AND IS NOT GUESSED AT. The "
            "MOTHER / MAIDEN NAME row reads 'Unknown' - see negative N049. So slot 123 "
            "stays open and this man stands on the chart without a spouse beside him.",
            "WHAT WOULD CORROBORATE HIM: his daughter's 1880s marriage record; a "
            "Delaware or Madison County census household containing a James Ray with a "
            "daughter born in the early 1860s; or an Indiana naturalisation record, "
            "which the Ireland birthplace makes newly worth searching.",
        ],
    })
    child["father_id"] = pid
    child.setdefault("source_ids", [])
    if MID not in child["source_ids"]:
        child["source_ids"].append(MID)
    write_atomic(REC / "persons.json", persons)
    print("persons.json: added ahn 122 %s (James Ray); linked to ahn 61" % pid)

# --------------------------------------------------------------- event
events = json.loads((REC / "events.json").read_text(encoding="utf-8"))
if not any(e.get("event_id") == EVENT for e in events):
    events.append({
        "event_id": EVENT, "type": "parentage", "person_ahn": 61,
        "person_name": "Mattie Ray", "date": "1933", "date_precision": "year",
        "place": "Harrison Township, Delaware County, Indiana",
        "source_ids": SRCL, "confidence": "CONFIRMED",
        "identity_id": IDENT, "reading_id": EVENT + "-parents",
        "reading_ids": [EVENT + "-parents", EVENT + "-identity"],
        "engine_targets": ["RAY389-parents", "RAY389-ident"],
        "parents": ["James Ray", ""],
        "quote": ("FULL NAME: Mattie Chapman | NAME OF HUSBAND OR WIFE: Cloud Chapman | "
                  "AGE: 71 years 6 months 21 days | BIRTHPLACE: Ind. | FATHER NAME: "
                  "James Ray | FATHER BIRTHPLACE: Ireland | MOTHER MAIDEN NAME: Unknown "
                  "| MOTHER BIRTHPLACE: Unknown | INFORMANT: Herman Hatton, Alexandria "
                  "Ind. | DATE OF DEATH: July 27, 1933"),
        "basis": ("An Indiana death certificate after 1899 devotes printed rows of the "
                  "decedent's own particulars to the father's name and the mother's "
                  "maiden name, so it names a parent FOR THE DECEASED HERSELF. Here it "
                  "names ONE: the father's row reads James Ray and both mother's rows "
                  "read Unknown. Both required reader families read the band blind, one "
                  "vote each, and agree without hedging on both outcomes. "
                  "|| THE IDENTIFICATION DOES NOT REST ON THE NAME. The informant is "
                  "Herman Hatton of Alexandria - ahn 30, her son by her first husband. "
                  "The husband named is Cloud Chapman, matching a note the record wrote "
                  "before this document existed. Her father's surname, Ray, is the "
                  "maiden surname the chart already carried."),
        "read_by": ("Both required reader families, blind, one vote each, uncontrolled: "
                    "cowork-opus and cowork-fable on RAY389-parents and on RAY389-ident. "
                    "Neither contradicts the other anywhere on either band."),
        "note": ("CLOSES SLOT 122 ONLY. Slot 123 is NOT closed and is NOT filled: this "
                 "certificate's mother rows say Unknown, which kills this route to her "
                 "and is logged as negative N049. "
                 "|| NO BIRTH DATE IS REGISTERED. The sheet's own date of birth (Jan. 6 "
                 "1864) and its own age (71y 6m 21d, which implies 6 Jan 1862) disagree "
                 "by two years, and the chart's 1861 agrees with neither. A later "
                 "session must not lift 1864 out of the quote as settled."),
        "single_source_reason": (
            "An Indiana death certificate IS the determinate record class for "
            "parentage and only one exists per death; there is no second document of "
            "this class to corroborate it with. What IS independently corroborated is "
            "the part a wrong answer would turn on - that this is ahn 61: the informant "
            "is her son, already on the chart at ahn 30 from earlier work, and the "
            "second husband's surname matches a note the record wrote before this "
            "document was located. THE CORROBORATION STILL OWED: her marriage record to "
            "her first husband, and a census household containing a James Ray with a "
            "daughter born in the early 1860s. Neither has been searched."),
    })
    write_atomic(REC / "events.json", events)
    print("events.json: added", EVENT)
print("\nqueue-ledger slot 122 is still OPEN - it closes only after the decoy reviews.")
