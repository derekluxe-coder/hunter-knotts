import json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
persons={p["id"]:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
events ={e["event_id"]:e for e in json.load(open('record/events.json',encoding='utf-8'))}
rows=[("P0164","M","E0070"),("P0128","M","E0040"),("P0129","F","E0041"),("P0105","M","E0101"),
      ("P0130","M","E0070"),("P0131","M","E0070"),("P0132","M","E0040"),
      ("P0134","M","E0070"),("P0137","M","E0077"),("P0158","M","E0101")]
print("how events attach to a person (line 216-233 of build.py):")
print()
for pid,sex,eid in rows:
    p=persons[pid]; e=events[eid]
    own=[x.get("event_id") for x in (p.get("events") or [])]
    owned = eid in own
    print(f"{pid} {sex:1} <- {eid}  OWNED by {pid}? {'YES' if owned else '>>> NO <<<'}")
    print(f"    person name  : {p['name']}")
    print(f"    event filed under person_name: {e.get('person_name')!r}  type={e.get('type')!r}")
    print(f"    {pid} own events: {own if own else 'NONE'}")
    print()
