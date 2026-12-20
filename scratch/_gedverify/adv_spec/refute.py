import json, re, collections, sys
G = "scratch/_gedverify/adv_spec/audited.ged"
PJ = "scratch/_gedverify/adv_spec/audited_persons_joined.json"
raw = open(G, encoding="utf-8").read().split("\n")
lines = [(i+1, l) for i, l in enumerate(raw) if l != ""]

# 1. every level-1 "1 SOUR" in the file
l1 = [(n, l) for n, l in lines if l.startswith("1 SOUR")]
print("level-1 '1 SOUR' lines in whole file :", l1)

# 2. parse records
recs = collections.OrderedDict(); cur = None
for n, l in lines:
    if l.startswith("0 "):
        m = re.match(r"^0 @([^@]+)@ (\w+)$", l)
        cur = (m.group(1), m.group(2)) if m else ("__"+l, "OTHER")
        recs[cur] = []
    elif cur:
        recs[cur].append((n, l))
indi = {k[0]: v for k, v in recs.items() if k[1] == "INDI"}
print("INDI records parsed                  :", len(indi))

pj = json.load(open(PJ, encoding="utf-8"))
print("persons in persons_joined.json       :", len(pj))
sourced = {p["id"]: p for p in pj if p.get("source_ids")}
print("persons with non-empty source_ids    :", len(sourced))

cited = {pid for pid, body in indi.items() if any(l.startswith("2 SOUR ") for _, l in body)}
print("INDI records carrying >=1 '2 SOUR'   :", len(cited))
print("INDI records with NO citation at all :", len(indi) - len(cited))

zero = [pid for pid in sourced if pid in indi and pid not in cited]
print("SOURCED PERSONS WITH ZERO CITATION   :", len(zero))
zero.sort(key=lambda p: -len(sourced[p]["source_ids"]))
for pid in zero[:7]:
    p = sourced[pid]
    print(f"    {pid}  {p['name'][:45]:46s} {len(p['source_ids']):2d} documents, 0 citations")
