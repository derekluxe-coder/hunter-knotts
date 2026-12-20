import json, collections
R="record"
pj=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
events=json.load(open(f"{R}/events.json",encoding="utf-8"))
sources=json.load(open(f"{R}/sources.json",encoding="utf-8"))
srcids={s["id"] for s in sources}
EM=("birth","death","burial")

# 1. reproduce expected "2 SOUR" emission exactly as build.py does
emit=0; cited=set(); sup=0
for p in pj:
    if p.get("living"): sup+=1; continue
    for k in EM:
        f=p.get(k)
        if not f: continue
        for sid in f.get("sources",[]):
            if sid in srcids: emit+=1; cited.add(sid)
            else: print("GUARD DROP:",p["id"],k,sid)
print("living suppressed:",sup)
print("predicted 2 SOUR lines:",emit," distinct docs cited:",len(cited))

# 2. best() rivals within each person's own event list
rival=0; rivev=[]
nodate=0; ndev=[]
for p in pj:
    if p.get("living"): continue
    for k in EM:
        f=p.get(k); chosen=f["event_id"] if f else None
        for e in p.get("events",[]):
            if e["type"]!=k: continue
            s=e.get("source_ids") or []
            if not s: continue
            if not e.get("date"):
                nodate+=len(s); ndev.append((p["id"],e["event_id"],k,len(s)))
            elif e["event_id"]!=chosen:
                rival+=len(s); rivev.append((p["id"],e["event_id"],k,s))
print("LOST to best() dated-rival discard:",rival,"instances /",len(rivev),"events")
for r in rivev: print("    ",r)
print("LOST to no-date (best() returns None):",nodate,"instances /",len(ndev),"events")
for r in ndev: print("    ",r)

# 3. events never attached to any emitted person
attached={e["event_id"] for p in pj for e in p.get("events",[])}
un=[(e["event_id"],e["type"],len(e["source_ids"])) for e in events
    if (e.get("source_ids") or []) and e["event_id"] not in attached]
print("sourced events attached to NO person in persons_joined:",sum(x[2] for x in un),"instances",un)
# and of those, emitted kinds
print("   of emitted kind:",[x for x in un if x[1] in EM])
# 4. living-person losses
liv=[(p["id"],k,len(p[k]["sources"])) for p in pj if p.get("living") for k in EM if p.get(k)]
print("suppressed-living emitted-kind source instances:",sum(x[2] for x in liv),liv)
