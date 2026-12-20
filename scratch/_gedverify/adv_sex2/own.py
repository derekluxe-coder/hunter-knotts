import json, re, os
REC = r"C:\users\derek\hunter-knotts\record"
persons_raw = json.load(open(os.path.join(REC,"persons.json"), encoding="utf-8"))
persons = json.load(open(os.path.join(REC,"persons_joined.json"), encoding="utf-8"))
events  = json.load(open(os.path.join(REC,"events.json"), encoding="utf-8"))
idmap   = json.load(open(os.path.join(REC,"idmap.json"), encoding="utf-8"))
by_label = {k.lower():v for k,v in idmap["by_label"].items()}
by_ahn = idmap["by_ahn"]
name2id = {p["name"]:p["id"] for p in persons}

for e in events:
    if e.get("subject_is_not_a_person"): continue
    if e.get("person_ahn") is None and e.get("person_name"):
        label=e["person_name"]
        clean=re.sub(r"\s*\(.*?\)\s*$","",label).strip()
        k=re.sub(r"\s*\(.*?\)\s*$","",label).strip().lower()
        pid=by_label.get(k)
        e["person_id"]= name2id.get(clean) or pid
    elif e.get("person_ahn") is not None:
        e["person_id"]=by_ahn.get(str(e["person_ahn"]))

own={}
for e in events: own.setdefault(e.get("person_id"),[]).append(e.get("event_id"))

targets = {"P0164":"E0070","P0128":"E0040","P0129":"E0041","P0105":"E0101",
           "P0130":"E0070","P0131":"E0070","P0132":"E0040",
           "P0134":"E0070","P0137":"E0077","P0158":"E0101"}
ev_by_id={e["event_id"]:e for e in events}
for pid,eid in targets.items():
    nm=next((p["name"] for p in persons if p["id"]==pid),"?")
    e=ev_by_id[eid]
    print(f"{pid} {nm!r}  cited {eid} (person_id={e.get('person_id')}, person_name={e.get('person_name')!r})  OWNED={'YES' if e.get('person_id')==pid else '>>> NO <<<'}   own events: {own.get(pid) or 'NONE'}")
