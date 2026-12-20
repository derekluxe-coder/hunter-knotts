import json
R="record"
events=json.load(open(f"{R}/events.json",encoding="utf-8"))
pj=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
EM={"birth","death","burial"}
# events of emitted kinds carrying sources but NO date -> best() returns None
nodate=[(e.get("person_id"),e["event_id"],e["type"],len(e["source_ids"]))
        for e in events if e["type"] in EM and (e.get("source_ids") or []) and not e.get("date")]
print("emitted-kind events WITH sources but NO date:",len(nodate))
for r in nodate: print("   ",r)
# best() rivals: emitted-kind, dated, with sources, but not the chosen event_id
chosen={}
for p in pj:
    for k in EM:
        f=p.get(k)
        if f: chosen[(p["id"],k)]=f["event_id"]
lost=[]
for e in events:
    if e["type"] in EM and e.get("date") and (e.get("source_ids") or []):
        key=(e.get("person_id"),e["type"])
        if key in chosen and chosen[key]!=e["event_id"]:
            lost.append((e.get("person_id"),e["event_id"],e["type"],e["source_ids"]))
print("dated rivals DISCARDED by best():",sum(len(x[3]) for x in lost),"instances in",len(x for x in [0]) if 0 else len(lost),"events")
for r in lost: print("   ",r)
ids={p["id"] for p in pj}
noperson=[(e["event_id"],e["type"],e["source_ids"]) for e in events
          if e["type"] in EM and (e.get("source_ids") or []) and e.get("person_id") not in ids]
print("emitted-kind sourced events with unresolvable person:",noperson)
# E0014 / E0208 specifically
for eid in ("E0014","E0015","E0208"):
    m=[e for e in events if e["event_id"]==eid]
    print(eid, "->", [(e.get("person_id"),e["type"],e.get("date"),e.get("source_ids")) for e in m])
