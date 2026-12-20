import re, json
G=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
pj={p["id"]:p for p in json.load(open("record/persons_joined.json",encoding="utf-8"))}
cur=None; have=set(); order=[]; nm={}
for l in G:
    m=re.match(r"^0 @(\w+)@ INDI$",l)
    if m: cur=m.group(1); order.append(cur); continue
    if l.startswith("0 "): cur=None; continue
    if cur and l.startswith("1 SEX "): have.add(cur)
    if cur and l.startswith("1 NAME "): nm[cur]=l[7:]
miss=[p for p in order if p not in have]
print(f"{len(miss)} INDI carry NO SEX line at all:")
for p in miss: print(f"  {p}  ged NAME={nm.get(p)!r}  ahn={pj[p].get('ahn')}")
