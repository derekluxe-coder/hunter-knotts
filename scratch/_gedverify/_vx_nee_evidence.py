#!/usr/bin/env python3
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = r"C:\users\derek\hunter-knotts"
events  = json.load(open(R+r"\record\events.json", encoding="utf-8"))
persons = json.load(open(R+r"\record\persons_joined.json", encoding="utf-8"))
P={p["id"]:p for p in persons}
print("events.json total:", len(events))
targets = {
 "P0143": ["Seel","Bäumlein","Anna"],
 "P0144": ["Heinlein","Brünner","Agnes"],
 "P0163": ["Wright","Bybee","Mildred"],
 "P0175": ["Walker","Waits","Josephine"],
 "P0176": ["Walker","Eades","Anna"],
}
for pid,keys in targets.items():
    print("\n==============", pid, repr(P[pid]["name"]), " source_ids=", P[pid].get("source_ids"))
    for k in keys:
        hits=[]
        for e in events:
            blob = json.dumps(e, ensure_ascii=False)
            if k in blob:
                where=[f for f in ("quote","person_name","parents","summary","note","place") if k in json.dumps(e.get(f),ensure_ascii=False)]
                hits.append((e["event_id"], e.get("type"), where))
        print("   key %-12r -> %d events %s" % (k, len(hits), hits[:8]))
