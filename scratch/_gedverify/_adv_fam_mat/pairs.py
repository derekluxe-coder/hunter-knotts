import json, re, collections
E=json.load(open("record/events.json",encoding="utf-8"))
P=json.load(open("record/persons.json",encoding="utf-8"))
if isinstance(P,dict): P=P.get("persons",P)
byid={p["id"]:p for p in P}
pe=[e for e in E if e.get("type")=="parentage"]
print("sample parentage event keys:", sorted(pe[0].keys()))
print(json.dumps(pe[0], ensure_ascii=False)[:600])
# parent-child assertions implied by persons.json (what FAM/CHIL encodes)
pairs=set()
for p in P:
    for k in ("father_id","mother_id"):
        if p.get(k): pairs.add((p["id"],p[k],k))
print("\nparent-child assertions encoded by FAM HUSB/WIFE+CHIL:", len(pairs))
# which of those are covered by a parentage event (match by child name)
names={}
for e in pe:
    c=e.get("child") or e.get("person") or e.get("subject")
    names.setdefault(c,[]).append(e)
print("parentage events:", len(pe), "distinct child keys:", len(names))
