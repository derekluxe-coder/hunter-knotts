import json
R='record/'
events=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
idmap=json.load(open(R+'idmap.json',encoding='utf-8'))
by_ahn=idmap['by_ahn']; by={p['id']:p for p in pj}
print("events.json has a person_id key on disk for:",
      sum(1 for e in events if 'person_id' in e), "of", len(events), "events")
reach=set()
for p in pj:
    if p.get('living'): continue
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): reach.add(f['event_id'])
for e in events:
    if e['event_id'] in reach or e['type'] not in ('birth','death','burial'): continue
    pid=by_ahn.get(str(e.get('person_ahn'))) if e.get('person_ahn') is not None else None
    p=by.get(pid)
    if p is None:
        why="person not a record in persons_joined (no ahn / not in idmap)"
        w=None
    else:
        w=p.get(e['type'])
        if not e.get('date'):
            why=f"event has NO date -> best() skips it (place={e.get('place')!r})"
        elif w is None:
            why="person's fact slot is EMPTY yet this dated event exists -> outright loss"
        elif w['event_id']!=e['event_id']:
            why=f"LOST best() contest to {w['event_id']} {w['date']} ({w['confidence']})"
        else:
            why="?? should be reachable"
    print(f"{e['event_id']:7} {e['type']:7} date={str(e.get('date')):22} ahn={str(e.get('person_ahn')):5} "
          f"living={bool(p and p.get('living'))} :: {why}")
