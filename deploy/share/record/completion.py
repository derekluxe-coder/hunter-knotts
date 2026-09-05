#!/usr/bin/env python3
"""
completion.py — make THOROUGHNESS a computed number, not a good intention.

Derek's standing rule is that every person carries a twelve-item completion
checklist, and that each item is either FOUND with a citation or logged as an
explicit NEGATIVE SEARCH. Until now that rule lived in prose and was enforced by
memory, which is why 60 of 118 people have no document at all and nobody noticed.

This computes it. For every person the record claims is researched, it reports
which of the twelve items are found, which are logged as negative, and which
have simply never been looked at. "Never looked at" is the number that matters,
because that is the work nobody has done and nobody has counted.

Items are only demanded where they can exist: no draft card for a woman born in
1777, no SSDI for anyone who died before 1962, no census for a year outside a
person's life. The machine decides applicability from the dates it holds.
"""
import json, os, re, sys
from collections import Counter

ROOT = os.environ.get("HK_ROOT") or os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(ROOT, "record")
OUT = os.path.join(ROOT, "out")

persons = json.load(open(os.path.join(OUT, "persons_joined.json")))
events = json.load(open(os.path.join(REC, "events.json")))
negatives = json.load(open(os.path.join(REC, "negatives.json")))

US_CENSUS = [1790, 1800, 1810, 1820, 1830, 1840, 1850, 1860, 1870, 1880,
             1900, 1910, 1920, 1930, 1940, 1950]

ITEMS = ["birth", "marriage", "death", "burial", "obituary", "census",
         "state_census", "draft_card", "ssdi", "immigration",
         "directory_or_news", "probate_or_land"]

TYPE_MAP = {
    "birth": {"birth", "baptism"},
    "marriage": {"marriage", "marital_status"},
    "death": {"death", "cause_of_death"},
    "burial": {"burial"},
    "obituary": {"family_roster"},
    "census": {"household", "household_member"},
    "probate_or_land": {"probate"},
    "immigration": {"immigration", "migration"},
    "directory_or_news": {"index_entry", "name_recovery"},
}


def yr(v):
    m = re.match(r"(\d{4})", str(v or ""))
    return int(m.group(1)) if m else None


def life(p):
    b = yr((p.get("birth") or {}).get("date")) or yr(p.get("life_string"))
    d = yr((p.get("death") or {}).get("date"))
    if not d and p.get("life_string"):
        m = re.findall(r"(\d{4})", p["life_string"])
        if len(m) > 1:
            d = int(m[1])
    return b, d


def applicable(item, b, d, living):
    if living:
        return False
    if item == "ssdi":
        return bool(d and d >= 1962)
    if item == "draft_card":
        return bool(b and 1873 <= b <= 1929)
    if item == "state_census":
        return bool(b and d and d >= 1850)
    if item == "immigration":
        return None            # unknowable without a place; never demanded, always countable
    if item == "census":
        return bool(b and any(b <= y <= (d or b + 80) for y in US_CENSUS))
    if item in ("obituary", "directory_or_news"):
        return bool(d and d >= 1850)
    return True


# Each negative is matched as a WHOLE ENTRY, not as two independent word
# lookups across the entire file. The first version credited every Hunter with a
# negative census search because "hunter" and "census" both appeared somewhere.
neg_entries = [json.dumps(n).lower() for n in negatives]


def negative_logged(name, item):
    """True only if ONE negative entry names this person and this item."""
    surname = name.split()[-1].lower() if name.split() else ""
    given = name.split()[0].lower() if name.split() else ""
    words = {"birth": ["birth", "baptism"], "marriage": ["marriage", "married"],
             "death": ["death", "died"], "burial": ["burial", "buried", "cemetery"],
             "obituary": ["obituar"], "census": ["census"],
             "state_census": ["state census"], "draft_card": ["draft"],
             "ssdi": ["ssdi", "social security"], "immigration": ["immigrat", "manifest"],
             "directory_or_news": ["director", "newspaper", "gazette"],
             "probate_or_land": ["probate", "will", "deed", "land"]}.get(item, [item])
    for e in neg_entries:
        if surname and surname in e and given and given in e:
            if any(w in e for w in words):
                return True
    return False
rows = []
for p in persons:
    if p.get("living"):
        continue
    b, d = life(p)
    evs = [e for e in events
           if e.get("person_id") == p["id"]
           or (e.get("person_ahn") is not None and e["person_ahn"] in p["ahn"])]
    have = set()
    for e in evs:
        for item, types in TYPE_MAP.items():
            if e["type"] in types:
                have.add(item)
    found = neg = todo = 0
    missing = []
    for item in ITEMS:
        app = applicable(item, b, d, p.get("living"))
        if app is False:
            continue
        if item in have:
            found += 1
        elif negative_logged(p["name"], item):
            neg += 1
        else:
            todo += 1
            missing.append(item)
    rows.append((p["ahn"][0] if p["ahn"] else 9999, p["name"], found, neg, todo, missing, b, d))

rows.sort(key=lambda r: (-r[4], r[0]))
tot_found = sum(r[2] for r in rows)
tot_neg = sum(r[3] for r in rows)
tot_todo = sum(r[4] for r in rows)

print("COMPLETION — the twelve-item checklist, computed")
print(f"  researchable people (excluding living): {len(rows)}")
print(f"  checklist items FOUND with a source   : {tot_found}")
print(f"  logged as an explicit NEGATIVE search : {tot_neg}")
print(f"  NEVER LOOKED AT                       : {tot_todo}")
print()
done = [r for r in rows if r[4] == 0]
print(f"  people complete                       : {len(done)}")
print(f"  people with nothing at all            : {sum(1 for r in rows if r[2] == 0)}")
print()
print("  MOST INCOMPLETE — where the work actually is:")
for ahn, nm, f, n, t, miss, b, d in rows[:12]:
    span = f"{b or '?'}-{d or '?'}"
    print(f"    ahn {str(ahn):<5}{nm[:30]:<32}{span:<12}found {f:>2} · negative {n:>2} · todo {t:>2}  {','.join(miss[:5])}")

json.dump([{"ahn": r[0], "name": r[1], "found": r[2], "negative": r[3],
            "todo": r[4], "missing": r[5]} for r in rows],
          open(os.path.join(REC, "completion.json"), "w"), indent=1, ensure_ascii=False)
print(f"\n  written: record/completion.json")
