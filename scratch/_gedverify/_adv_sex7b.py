import json,re
ev=json.load(open("record/events.json",encoding="utf-8"))
persons=json.load(open("record/persons_joined.json",encoding="utf-8"))
byid={p["id"]:p for p in persons}
targets={
 "P0143":["Bäumlein","Seel","Anna"],
 "P0144":["Brünner","Heinlein","Agnes"],
 "P0163":["Bybee","Wright","Mildred"],
 "P0175":["Waits","Walker","Josephine"],
 "P0176":["Eades","Walker","Anna"],
}
for pid,keys in targets.items():
    p=byid[pid]
    print("="*100)
    print(pid, p["name"], "sources:", p["source_ids"])
    # any event whose quote/basis/spouse/parents mentions a distinctive token
    distinct=keys[1]  # maiden surname
    given=keys[2]
    for e in ev:
        fields={k:e.get(k) for k in ("quote","basis","note","spouse_name","person_name","parents","name_note","subject_note")}
        blob=" | ".join(str(v) for v in fields.values() if v)
        if given in blob and (distinct in blob or keys[0] in blob):
            print(f"  EVT {e.get('event_id')} type={e.get('type')} person_name={e.get('person_name')!r}")
            for k in ("quote","parents","spouse_name"):
                if e.get(k): print(f"     {k}: {str(e[k])[:300]}")
