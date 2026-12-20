import json
R='record/'
events=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
ids={p['id'] for p in pj}
reach=set()
for p in pj:
    if p.get('living'): continue
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): reach.add(f['event_id'])
for e in events:
    if e['event_id'] in reach or e['type'] not in ('birth','death','burial'): continue
    print(f"{e['event_id']:7} {e['type']:8} date={str(e.get('date')):12} "
          f"person_id={e.get('person_id')!r} in_tree={e.get('person_id') in ids} "
          f"ahn={e.get('person_ahn')!r} name={(e.get('person_name') or '')[:38]!r}")
