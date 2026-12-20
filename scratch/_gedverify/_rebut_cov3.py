import json, collections, re
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
ev=json.load(open('record/events.json',encoding='utf-8'))
byid={e['event_id']:e for e in ev}

reach=set(); reach_all=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'):
            reach_all.add(f['event_id'])
            if not p.get('living'): reach.add(f['event_id'])
print('events in record/events.json:', len(ev))
print('reachable via emitted BIRT/DEAT/BURI (non-living):', len(reach))
print('reachable incl. living (suppressed):', len(reach_all))
missing=[e for e in ev if e['event_id'] not in reach]
print('NOT represented:', len(missing))
c=collections.Counter(e['type'] for e in missing)
for t,n in c.most_common(): print(f'{n:5d}  {t}')
print('distinct missing types:', len(c))
