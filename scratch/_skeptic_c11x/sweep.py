# Skeptic sweep for C11: do rules OUTSIDE the tool's four reproduce sources.json's anchors?
# Prints counts only. No names, no emails, no kit numbers.
import json, re, unicodedata

PUB = {"Jones":466,"Walker":303,"Hunter":119,"Stephens":133,"Murphy":98,"Kilgore":16,
       "Hatton":14,"Brunner":12,"McDermott":6,"Bybee":6,"Biby":3,"Brunton":3,"Knotts":2,
       "Bouse":1,"Brouse":0,"Mehling":0,"Birkinbine":0}
# sources.json hedges Stephens as 133-136 and writes "Stephens/Stephen"
RANGE = {"Stephens": (133,136)}

b = json.load(open("dna/ftdna/matches_20260904.json", encoding="utf-8"))
M = b["matches"]

def flat(parts):
    s = " ".join(str(p or "") for p in parts)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]+", " ", s.lower())

def fields(x, spec):
    out = []
    if "name" in spec: out.append(x.get("name"))
    if "last" in spec: out.append(x.get("lastName"))
    if "first" in spec: out += [x.get("firstName"), x.get("middleName")]
    if "anc" in spec: out += [x.get("maternalAncestorName"), x.get("paternalAncestorName")]
    if "sn" in spec: out += [s.get("surname") for s in (x.get("surnames") or []) if isinstance(s, dict)]
    if "loc" in spec: out += [s.get("location") for s in (x.get("surnames") or []) if isinstance(s, dict)]
    if "note" in spec: out.append(x.get("note"))
    if "ctry" in spec: out += [x.get("paternalCountry"), x.get("maternalCountry")]
    if "rel" in spec: out.append(x.get("familyTreeRelationshipName"))
    return out

SPECS = ["name+last+anc+sn", "name+anc+sn", "name+last+anc+sn+loc", "name+last+anc+sn+note",
         "name+last+first+anc+sn", "name+last+anc+sn+note+ctry+rel", "sn", "name+last", "anc+sn",
         "name+last+anc+sn+loc+note"]

def spec_parts(s): return set(s.split("+"))

def cache(spec):
    return [flat(fields(x, spec_parts(spec))) for x in M]

CACHES = {s: cache(s) for s in SPECS}
RAWCACHE = {s: [" ".join(str(p or "") for p in fields(x, spec_parts(s))) for x in M] for s in SPECS}
WHOLE = [re.sub(r"[^a-z]+", " ", json.dumps({k:v for k,v in x.items()
          if k not in ("email","profileUrl","eKit","matchResultId","ownerResultId",
                       "mhTreeUrl","sharedTreeUrl","wikiTreeUrl","timePredictorUrl")},
          ensure_ascii=False).lower()) for x in M]

def score(counts):
    ok = 0
    for n,v in PUB.items():
        c = counts[n]
        if n in RANGE and RANGE[n][0] <= c <= RANGE[n][1]: ok += 1
        elif c == v: ok += 1
    return ok

def score_strict(counts):
    return sum(1 for n,v in PUB.items() if counts[n]==v)

results = []
def add(label, fn):
    counts = {n: fn(n) for n in PUB}
    results.append((label, score_strict(counts), score(counts), counts))

for spec in SPECS:
    txt = CACHES[spec]
    add(f"substring rows [{spec}]", lambda n, t=txt: sum(1 for s in t if n.lower() in s))
    add(f"whole-word rows [{spec}]", lambda n, t=txt: sum(1 for s in t if re.search(r"\b"+n.lower()+r"\b", s)))
    add(f"word-prefix rows [{spec}]", lambda n, t=txt: sum(1 for s in t if re.search(r"\b"+n.lower(), s)))
    add(f"mentions [{spec}]", lambda n, t=txt: sum(s.count(n.lower()) for s in t))
    raw = RAWCACHE[spec]
    add(f"case-SENSITIVE substring rows [{spec}]", lambda n, t=raw: sum(1 for s in t if n in s))

add("substring rows [whole row json, ids stripped]", lambda n: sum(1 for s in WHOLE if n.lower() in s))
add("whole-word rows [whole row json]", lambda n: sum(1 for s in WHOLE if re.search(r"\b"+n.lower()+r"\b", s)))

# surnames[] entry-level mention counts
SN = [[re.sub(r"[^a-z]+"," ",unicodedata.normalize("NFKD",str(s.get("surname") or "")).lower())
       for s in (x.get("surnames") or []) if isinstance(s, dict)] for x in M]
NAMES = [flat([x.get("name"), x.get("lastName"), x.get("maternalAncestorName"), x.get("paternalAncestorName")]) for x in M]
def entry_mentions(n):
    k = n.lower()
    tot = 0
    for i,x in enumerate(M):
        tot += sum(1 for s in SN[i] if k in s)
        tot += 1 if k in NAMES[i] else 0
    return tot
add("surnames[]-entry mentions + 1 per name-field hit", entry_mentions)

results.sort(key=lambda r: (-r[2], -r[1]))
print(f"{'rule':58} strict range")
for label, st, rg, counts in results[:14]:
    print(f"{label:58} {st:>6} {rg:>5}   " + " ".join(f"{n[:4]}={counts[n]}" for n in ("Jones","Walker","Hunter","Stephens","Murphy","Hatton")))
print()
best = max(r[2] for r in results)
print("max anchors reproduced by ANY of the", len(results), "rules tried here:", best, "/ 17 (range-aware);",
      max(r[1] for r in results), "/ 17 (strict 133)")
