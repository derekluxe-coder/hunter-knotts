import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
events=json.load(open("record/events.json",encoding="utf-8"))
MW=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
FW=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"
g="Brünner"
print("=== every event whose quote contains %r, in scan order ==="%g)
for i,e in enumerate(events):
    q=e.get("quote") or ""
    if g not in q: continue
    seg=q[max(0,q.find(g)-70): q.find(g)+40]
    m=re.search(MW,seg,re.I); f=re.search(FW,seg,re.I); x=re.search(g+r"in\b",q)
    print("idx=%-4d %s  M=%-11s F=%-9s -in=%-11s"%(i,e.get("event_id"),
        m.group(0) if m else "-", f.group(0) if f else "-", x.group(0) if x else "-"))
print()
print("=== E0070 quote (the event that decides M for 4 people) ===")
for e in events:
    if e.get("event_id")=="E0070":
        print(repr(e.get("quote"))[:1200]); print("type=",e.get("type"),"date=",e.get("date"))
print()
print("=== does the -in branch EVER fire anywhere in the corpus? ===")
persons=json.load(open("record/persons_joined.json",encoding="utf-8"))
hits=0
for p in persons:
    gg=p["name"].split(",")[0].split()[-1] if p["name"] else ""
    if not gg: continue
    for i,e in enumerate(events):
        q=e.get("quote") or ""
        if gg not in q: continue
        seg=q[max(0,q.find(gg)-70): q.find(gg)+40]
        if re.search(MW,seg,re.I) or re.search(FW,seg,re.I): continue
        if re.search(gg+r"in\b",q):
            hits+=1
            print("  REACHABLE-IN-PRINCIPLE: %s %r -> ev idx=%d %s"%(p["id"],gg,i,e.get("event_id")))
            break
print("persons for whom some event would fire -in with no competing word:",hits)
