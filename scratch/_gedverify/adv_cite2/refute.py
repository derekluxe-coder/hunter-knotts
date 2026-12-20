import json, re, sys, collections
GED = sys.argv[1]
raw = open(GED, encoding="utf-8").read().split("\n")
if raw and raw[-1]=="" : raw = raw[:-1]

# 1. every level-1 SOUR line anywhere in the file
lvl1 = [(i+1, l) for i,l in enumerate(raw) if re.match(r"^1 SOUR(\s|$)", l)]
print("level-1 '1 SOUR' lines in whole file :", lvl1)

# 2. parse records
recs = []; cur=None
for i,l in enumerate(raw):
    if l.startswith("0 "):
        if cur: recs.append(cur)
        cur = {"start": i+1, "head": l, "lines": []}
    else:
        cur["lines"].append((i+1, l))
if cur: recs.append(cur)

indi = [r for r in recs if r["head"].endswith(" INDI")]
print("INDI records                        :", len(indi))

def pid(r): return r["head"].split("@")[1]

cited = {}
for r in indi:
    n = sum(1 for _,l in r["lines"] if re.match(r"^[1-9] SOUR @", l))
    cited[pid(r)] = n
with_any = [k for k,v in cited.items() if v>0]
print("INDI records with >=1 SOUR pointer   :", len(with_any))
print("INDI records with ZERO SOUR pointer  :", len(indi)-len(with_any))

# depth histogram of SOUR pointer lines inside INDI
d = collections.Counter(l.split()[0] for r in indi for _,l in r["lines"] if re.match(r"^[1-9] SOUR @", l))
print("depth histogram of SOUR ptr in INDI  :", dict(d))

pj = json.load(open("record/persons_joined.json", encoding="utf-8"))
print("persons_joined records               :", len(pj))
srcd = [p for p in pj if p.get("source_ids")]
print("persons with non-empty source_ids    :", len(srcd))
print("persons with p['sourced'] true       :", sum(1 for p in pj if p.get("sourced")))

ged_ids = set(cited)
missing = [p for p in srcd if p["id"] in ged_ids and cited[p["id"]]==0]
print("SOURCED PERSONS WITH ZERO CITATION   :", len(missing))
missing.sort(key=lambda p: -len(p["source_ids"]))
for p in missing[:8]:
    print("   %-7s %-46.46s %2d documents, %d citations" % (p["id"], p["name"], len(p["source_ids"]), cited[p["id"]]))

# living-suppressed persons among the missing?
print("of those, flagged living             :", sum(1 for p in missing if p.get("living")))
# persons in json but absent from ged
print("sourced persons not in GED at all    :", len([p for p in srcd if p["id"] not in ged_ids]))
