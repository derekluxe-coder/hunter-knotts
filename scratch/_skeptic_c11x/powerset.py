# Exhaustive-ish: every subset of 10 candidate field groups x {substring, whole-word, word-prefix}
# Counts matches (rows). Prints counts only.
import json, re, unicodedata
from itertools import combinations

PUB = {"Jones":466,"Walker":303,"Hunter":119,"Stephens":133,"Murphy":98,"Kilgore":16,
       "Hatton":14,"Brunner":12,"McDermott":6,"Bybee":6,"Biby":3,"Brunton":3,"Knotts":2,
       "Bouse":1,"Brouse":0,"Mehling":0,"Birkinbine":0}
RANGE = {"Stephens": (133, 136)}

M = json.load(open("dna/ftdna/matches_20260904.json", encoding="utf-8"))["matches"]

def norm(v):
    s = unicodedata.normalize("NFKD", str(v or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]+", " ", s.lower())

FIELDS = {
 "name":  lambda x: norm(x.get("name")),
 "last":  lambda x: norm(x.get("lastName")),
 "first": lambda x: norm(str(x.get("firstName"))+" "+str(x.get("middleName"))),
 "matA":  lambda x: norm(x.get("maternalAncestorName")),
 "patA":  lambda x: norm(x.get("paternalAncestorName")),
 "sn":    lambda x: norm(" ".join(str(s.get("surname") or "") for s in (x.get("surnames") or []) if isinstance(s,dict))),
 "loc":   lambda x: norm(" ".join(str(s.get("location") or "") for s in (x.get("surnames") or []) if isinstance(s,dict))),
 "note":  lambda x: norm(x.get("note")),
 "ctry":  lambda x: norm(str(x.get("paternalCountry"))+" "+str(x.get("maternalCountry"))),
 "rel":   lambda x: norm(str(x.get("familyTreeRelationshipName"))+" "+str(x.get("relationshipRange"))),
}
FK = list(FIELDS)
TXT = {f: [FIELDS[f](x) for x in M] for f in FK}

MODES = {
  "substring":  lambda n, s: n in s,
  "whole-word": lambda n, s: re.search(r"\b"+n+r"\b", s) is not None,
  "word-prefix":lambda n, s: re.search(r"\b"+n, s) is not None,
}

# per (mode, field, anchor) -> set of row indices
SETS = {}
for mode, fn in MODES.items():
    for f in FK:
        t = TXT[f]
        for a in PUB:
            SETS[(mode, f, a)] = {i for i, s in enumerate(t) if fn(a.lower(), s)}

def score(counts, rangeaware):
    ok = 0
    for n, v in PUB.items():
        c = counts[n]
        if rangeaware and n in RANGE and RANGE[n][0] <= c <= RANGE[n][1]: ok += 1
        elif c == v: ok += 1
    return ok

best_strict = (0, None, None)
best_range = (0, None, None)
tot = 0
for r in range(1, len(FK)+1):
    for sub in combinations(FK, r):
        for mode in MODES:
            tot += 1
            counts = {}
            for a in PUB:
                u = set()
                for f in sub:
                    u |= SETS[(mode, f, a)]
                counts[a] = len(u)
            ss, sr = score(counts, False), score(counts, True)
            if ss > best_strict[0]: best_strict = (ss, (mode, sub), dict(counts))
            if sr > best_range[0]:  best_range  = (sr, (mode, sub), dict(counts))

print("rule variants evaluated:", tot)
print("BEST strict(Stephens==133):", best_strict[0], "/17 ->", best_strict[1])
print("   ", {k: best_strict[2][k] for k in ("Jones","Walker","Hunter","Stephens","Murphy","Hatton")})
print("BEST range-aware(133<=Stephens<=136):", best_range[0], "/17 ->", best_range[1])
print("   ", {k: best_range[2][k] for k in ("Jones","Walker","Hunter","Stephens","Murphy","Hatton")})
print("ANY rule reproducing all 17?", best_strict[0] == 17 or best_range[0] == 17)
