import json,os
REC=r"C:\users\derek\hunter-knotts\record"
events=json.load(open(os.path.join(REC,"events.json"),encoding="utf-8"))
persons=json.load(open(os.path.join(REC,"persons_joined.json"),encoding="utf-8"))
ev={e["event_id"]:e for e in events}
for eid in ("E0049","E0046","E0044","E0043"):
    e=ev[eid]; print(eid,"|",e.get("type"),"|",e.get("person_name")); print("   Q:",e.get("quote")[:260]); print()
for pid in ("P0130","P0132","P0128","P0164","P0131","P0105"):
    p=next(x for x in persons if x["id"]==pid)
    print(pid, repr(p["name"]), "ahn=",p["ahn"], "role=",p.get("role"), "kin_raw=",repr(p.get("kin_raw"))[:120], "life=",repr(p.get("life_string"))[:60])
