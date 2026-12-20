import json,re
P={p["id"]:p for p in json.load(open("record/persons_joined.json",encoding="utf-8"))}
E=json.load(open("record/events.json",encoding="utf-8"))
p=P["P0130"]
print("P0130 name:",p["name"],"| ahn:",p["ahn"],"| living:",p.get("living"))
print("  life_string:",str(p.get("life_string"))[:200])
print("  kin_raw:",str(p.get("kin_raw"))[:300])
_given=p["name"].split(",")[0].split()[-1]
print("  _given token used by build.py tier4:",repr(_given))
for e in E:
    q=e.get("quote") or ""
    if _given and _given not in q: continue
    seg=q[max(0,q.find(_given)-70):q.find(_given)+40]
    if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",seg,re.I):
        print("  TRIGGERED 'M' by event:",e.get("id"),e.get("type"),e.get("date"))
        print("  segment:",repr(seg)); break
    if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",seg,re.I) or re.search(_given+r"in\b",q):
        print("  TRIGGERED 'F' by",e.get("id")); break
print()
print("ged record for P0130:")
L=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
i=L.index("0 @P0130@ INDI")
for n,l in enumerate(L[i:i+9],start=i+1): print(f"  {n}: {l}")
