import json, collections
E=json.load(open("record/events.json",encoding="utf-8"))
if isinstance(E,dict):
    print("events.json is dict, keys:", list(E)[:10]); E=E.get("events",E)
print("total events:", len(E))
print("types:", collections.Counter(e.get("type") for e in E))
for t in ("parentage","marriage"):
    ev=[e for e in E if e.get("type")==t]
    docs=set(s for e in ev for s in (e.get("source_ids") or []))
    nosrc=[e for e in ev if not (e.get("source_ids") or [])]
    print(f"{t}: events={len(ev)} distinct docs={len(docs)} events_with_no_source={len(nosrc)}")
