import json, collections
pj=json.load(open("record/persons_joined.json",encoding="utf-8"))
ev=json.load(open("record/events.json",encoding="utf-8"))
byid={e["event_id"]:e for e in ev}
owned=set()
kept=0; rival=[]; nodate=[]
for p in pj:
    for k in ("birth","death","burial"):
        chosen=(p.get(k) or {}).get("event_id")
        cands=[e for e in p.get("events",[]) if e["type"]==k]
        for e in cands:
            owned.add(e["event_id"])
            n=len(e.get("source_ids") or [])
            if not n: continue
            if chosen is None: nodate.append((p["id"],k,e["event_id"],n))
            elif e["event_id"]!=chosen: rival.append((p["id"],k,e["event_id"],n,chosen,e.get("source_ids")))
            else: kept+=n
bdb=[e for e in ev if e["type"] in ("birth","death","burial")]
unowned=[e for e in bdb if e["event_id"] not in owned and (e.get("source_ids") or [])]
print("2 SOUR lines predicted from kept:",kept)
print("LOST to best() rival-discard:",sum(x[3] for x in rival))
for x in rival: print("   ",x)
print("LOST to no-date (best->None):",sum(x[3] for x in nodate))
for x in nodate: print("   ",x)
print("LOST to event not on any person:",sum(len(e.get('source_ids') or []) for e in unowned))
for e in unowned: print("   ",e["event_id"],e["type"],e.get("person_name"),e.get("subject_is_not_a_person"),e.get("source_ids"))
tot=sum(len(e.get("source_ids") or []) for e in bdb)
print("total b/d/b instances:",tot,"= kept",kept,"+ rival",sum(x[3] for x in rival),"+ nodate",sum(x[3] for x in nodate),"+ unowned",sum(len(e.get('source_ids') or []) for e in unowned))
