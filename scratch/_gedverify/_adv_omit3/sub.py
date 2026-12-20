import json, collections
R='record/'
events=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
by={p['id']:p for p in pj}
reach=set()
for p in pj:
    if p.get('living'): continue
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): reach.add(f['event_id'])
miss=[e for e in events if e['event_id'] not in reach]

par=[e for e in miss if e['type']=='parentage']
print("parentage missing:",len(par),
      "| with source_ids:",sum(1 for e in par if e.get('source_ids')),
      "| with quote:",sum(1 for e in par if (e.get('quote') or '').strip()),
      "| with BOTH:",sum(1 for e in par if e.get('source_ids') and (e.get('quote') or '').strip()),
      "| with date:",sum(1 for e in par if e.get('date')),
      "| with place:",sum(1 for e in par if e.get('place')))
hh=[e for e in miss if e['type']=='household']
print("household missing:",len(hh),
      "| with date AND place:",sum(1 for e in hh if e.get('date') and e.get('place')))
mar=[e for e in miss if e['type']=='marriage']
print("marriage missing:",len(mar),"| with date:",sum(1 for e in mar if e.get('date')),
      "| with place:",sum(1 for e in mar if e.get('place')),
      "| with source_ids:",sum(1 for e in mar if e.get('source_ids')))
# persons_joined has p['marriage'] computed but never emitted:
nm=sum(1 for p in pj if p.get('marriage'))
print("persons with a computed p['marriage'] fact that is never emitted:",nm)

print()
print("--- dropped birth/death/burial: why? ---")
for kind in ('birth','death','burial'):
    d=[e for e in miss if e['type']==kind]
    nodate=[e for e in d if not e.get('date')]
    living=[e for e in d if by.get(e.get('person_id'),{}).get('living')]
    noperson=[e for e in d if e.get('person_id') not in by]
    lost=[e for e in d if e.get('date') and e.get('person_id') in by
          and not by[e['person_id']].get('living')]
    print(f"{kind}: {len(d)} dropped | no date (best() ignores): {len(nodate)} "
          f"| person living-suppressed: {len(living)} | person not in tree: {len(noperson)} "
          f"| lost best() contest to another dated event: {len(lost)}")
    for e in lost:
        w=by[e['person_id']][kind]
        print(f"   {e['event_id']} {kind} {e.get('date')} ({e.get('confidence')}) "
              f"person={by[e['person_id']]['name']!r} -> emitted instead: {w['event_id']} {w['date']} ({w['confidence']})")
