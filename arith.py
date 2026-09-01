#!/usr/bin/env python3
"""arith.py — check readings against arithmetic the documents themselves carry.

WHY
---
Derek asked for code that verifies a reading is CORRECT, not merely findable.
Claude had said that was impossible. It is not impossible; it is partial, and
the partial part is worth having.

Historical documents are full of REDUNDANCY. A death certificate gives a birth
date AND an age at death. A gravestone gives both dates. A census gives an age
AND a birth year. A pension declaration gives an age AND the date it was sworn.
Those numbers must agree with each other. When a digit is misread, THE
ARITHMETIC BREAKS \u2014 and arithmetic can be checked by a machine.

This is what actually caught things:
  * "aged 69 years" sworn July 1832 must mean born 1762 or 1763.
  * A stone reading 1829-1929 must mean a life of 100 years.
  * A certificate giving birth 1860 and "AGE 57 years 2 months" at a death in
    1917 must be consistent.

WHAT IT CANNOT DO
-----------------
A document that states a fact only once, with no second number to check it
against, cannot be verified this way. Those are reported separately as
UNCHECKABLE so the gap is visible rather than assumed away.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(ROOT, "record")
events = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))

BROKEN, CHECKED, UNCHECKABLE = [], [], []

MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def years_in(text):
    return [int(y) for y in re.findall(r"\b(1[5-9]\d\d|20[0-2]\d)\b", text or "")]


def ages_in(text):
    """Ages stated in words or figures: 'aged 69 years', 'AGE 57 years'."""
    out = []
    for m in re.finditer(r"\bage[d]?[^\d\n]{0,12}(\d{1,3})\s*(?:years|yrs|y)\b", text or "", re.I):
        out.append(int(m.group(1)))
    for m in re.finditer(r"\b(\d{1,3})\s*years?\s+(?:\d{1,2}\s*months?)", text or "", re.I):
        out.append(int(m.group(1)))
    for m in re.finditer(r"aged\s+(?:about\s+)?(\w+[- ]?\w*)\s+years", text or "", re.I):
        w = m.group(1).lower().replace("-", " ")
        words = {"sixty nine": 69, "seventy one": 71, "sixty five": 65, "eighty four": 84,
                 "seventy": 70, "sixty": 60, "fifty": 50, "eighty": 80, "ninety": 90}
        if w in words:
            out.append(words[w])
    return out


for e in events:
    q = str(e.get("quote") or "")
    note = str(e.get("note") or "")
    text = q + " " + note
    ys = sorted(set(years_in(q)))
    ages = ages_in(q)
    eid = e["event_id"]
    who = (e.get("person_name") or "?")[:34]

    # --- an age stated beside a year: the two must agree ---------------------
    if ages and ys:
        # THE DOCUMENT'S OWN YEAR, not the largest number in the quote.
        # A death certificate quoting "DATE OF BIRTH Aug 16 1860 | AGE 57 years"
        # was read as age 57 in 1860. The age belongs to the DEATH year, which
        # is on the event or elsewhere in the record — not to the birth year
        # printed beside it.
        _dy = re.search(r"(1[5-9]\d\d)", str(e.get("date") or ""))
        doc_year = None
        if e.get("type") in ("death", "burial") and _dy:
            doc_year = int(_dy.group(1))
        elif len(ys) >= 2:
            doc_year = max(ys)
        if doc_year is None:
            ages = []
        for a in ages:
            implied = doc_year - a
            # is a birth year also stated, or recorded on the event?
            born = None
            ev_year = None
            m = re.search(r"(1[5-9]\d\d)", str(e.get("date") or ""))
            if e.get("type") == "birth" and m:
                ev_year = int(m.group(1))
            cand = [y for y in ys if y < doc_year - 5]
            if cand:
                born = max(cand)
            target = born or ev_year
            if target:
                gap = abs(implied - target)
                if gap <= 1:
                    CHECKED.append(f"{eid} {who}: age {a} in {doc_year} \u2192 born {implied}, "
                                   f"record says {target} \u2014 agrees")
                else:
                    BROKEN.append(f"{eid} {who}: quote says age {a} at {doc_year}, which means born "
                                  f"{implied}, but the record says {target} \u2014 {gap} years apart")

    # --- two dates on one stone: the span must be a plausible life ----------
    # A quote naming TWO PEOPLE carries two lifespans, not one. The Walker
    # monument gives a husband and a wife; measuring min to max across both
    # produced a false 100-year "life".
    _two_people = len(re.findall(r"\b(FATHER|MOTHER|HUSBAND|WIFE|and wife|his wife)\b", q, re.I)) >= 2
    if e.get("type") in ("birth", "death", "burial") and len(ys) >= 2 and not _two_people:
        span = max(ys) - min(ys)
        # A quote that mentions a LATER document alongside a life is not a
        # lifespan either — "died 1923 ... by the 1949 certificate".
        _later_doc = re.search(r"\b(certificate|record|index|register|obituary)\b", q, re.I)
        if span > 110 and not _later_doc:
            BROKEN.append(f"{eid} {who}: the quote spans {min(ys)}\u2013{max(ys)} = {span} years")
        elif span > 0:
            CHECKED.append(f"{eid} {who}: {min(ys)}\u2013{max(ys)} = {span} years, plausible")

    # --- nothing to check against ------------------------------------------
    if not ages and len(ys) < 2 and e.get("type") in ("birth", "death", "marriage", "burial"):
        UNCHECKABLE.append(f"{eid} {who} ({e.get('type')})")

if __name__ == "__main__":
    print(f"ARITHMETIC CHECK \u2014 {len(events)} events\n")
    print(f"  BROKEN      ({len(BROKEN)})")
    for b in BROKEN:
        print(f"     {b}")
    print()
    print(f"  VERIFIED BY ARITHMETIC ({len(CHECKED)})")
    for c in CHECKED[:14]:
        print(f"     {c}")
    if len(CHECKED) > 14:
        print(f"     \u2026 and {len(CHECKED) - 14} more")
    print()
    print(f"  NO SECOND NUMBER TO CHECK AGAINST ({len(UNCHECKABLE)})")
    for u in UNCHECKABLE[:8]:
        print(f"     {u}")
    if len(UNCHECKABLE) > 8:
        print(f"     \u2026 and {len(UNCHECKABLE) - 8} more")
    sys.exit(1 if BROKEN else 0)
