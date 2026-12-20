import json, io, re, collections
G = "record/hunter-knotts.ged"
raw = io.open(G, encoding="utf-8").read()
lines = raw.split("\n")
if lines and lines[-1] == "": lines.pop()
print("lines in file:", len(lines))

# 1. every level-1 SOUR line anywhere
lvl1 = [(i+1, l) for i, l in enumerate(lines) if l.startswith("1 SOUR")]
print('level-1 "1 SOUR" lines in whole file :', lvl1)

# 2. parse records
recs = []           # (xref, tag, [lines])
cur = None
for i, l in enumerate(lines):
    if l.startswith("0 "):
        if cur: recs.append(cur)
        m = re.match(r"^0 (?:@([^@]+)@ )?(\w+)", l)
        cur = {"xref": m.group(1), "tag": m.group(2), "start": i+1, "lines": []}
    elif cur is not None:
        cur["lines"].append((i+1, l))
if cur: recs.append(cur)
tally = collections.Counter(r["tag"] for r in recs)
print("record tally:", dict(tally))

indi = [r for r in recs if r["tag"] == "INDI"]
print("INDI records:", len(indi))

# 3. INDI with >=1 SOUR of ANY level
with_sour = [r for r in indi if any(re.match(r"^\d+ SOUR", l) for _, l in r["lines"])]
print("INDI carrying at least one SOUR (any level):", len(with_sour))
print("INDI carrying zero SOUR                   :", len(indi) - len(with_sour))

# 4. persons_joined source_ids
pj = json.load(io.open("record/persons_joined.json", encoding="utf-8"))
print("persons in persons_joined.json:", len(pj))
sourced = [p for p in pj if p.get("source_ids")]
print("persons with non-empty source_ids:", len(sourced))

sour_by_id = {r["xref"]: sum(1 for _, l in r["lines"] if re.match(r"^\d+ SOUR", l)) for r in indi}
missing = [p for p in sourced if sour_by_id.get(p["id"], 0) == 0]
print("SOURCED PERSONS WITH ZERO CITATION IN GED:", len(missing))
for p in sorted(missing, key=lambda p: -len(p["source_ids"]))[:8]:
    print(f"    {p['id']:7s} {p['name'][:46]:46s} {len(p['source_ids']):3d} source_ids, 0 citations  living={p.get('living')}")
