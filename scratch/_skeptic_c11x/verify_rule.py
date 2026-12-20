# Independent re-implementation (no shared helpers with the tool or my powerset script):
# case-insensitive, diacritic-folded SUBSTRING over lastName + surnames[].surname + surnames[].location,
# counted once per MATCH. Compare to record/sources.json's published anchors.
import json, unicodedata, re

pub = [("Jones",466),("Walker",303),("Hunter",119),("Stephens",133),("Murphy",98),
       ("Kilgore",16),("Hatton",14),("Brunner",12),("McDermott",6),("Bybee",6),("Biby",3),
       ("Brunton",3),("Knotts",2),("Bouse",1),("Brouse",0),("Mehling",0),("Birkinbine",0)]

rows = json.load(open("dna/ftdna/matches_20260904.json", encoding="utf-8"))["matches"]

def strip(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()

blobs = []
for x in rows:
    parts = [x.get("lastName") or ""]
    for s in (x.get("surnames") or []):
        if isinstance(s, dict):
            parts.append(s.get("surname") or "")
            parts.append(s.get("location") or "")
    blobs.append(strip(" | ".join(parts)))

print(f"{len(rows)} match rows read from dna/ftdna/matches_20260904.json")
print(f"{'anchor':12}{'published':>10}{'mine':>7}{'delta':>7}")
bad = 0
for n, v in pub:
    c = sum(1 for b in blobs if strip(n) in b)
    d = c - v
    bad += (d != 0)
    print(f"{n:12}{v:>10}{c:>7}{d:>+7}" + ("   <-- DISAGREES" if d else ""))
print()
print(f"anchors reproduced EXACTLY: {len(pub)-bad} / {len(pub)}")
