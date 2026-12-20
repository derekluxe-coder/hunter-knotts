import json, collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
ev=json.load(open('record/events.json',encoding='utf-8'))
emitted={}
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): emitted[f['event_id']]=(p,k,f)
reach=set(emitted)

print('=== dropped same-type facts (birth/death/burial) ===')
for e in ev:
    if e['type'] in ('birth','death','burial') and e['event_id'] not in reach:
        pid=e.get('person_id')
        p=next((x for x in pj if x['id']==pid), None)
        kept=p.get(e['type']) if p else None
        print(f"{e['event_id']} {e['type']:8s} {pid} {e.get('person_name')!r}")
        print(f"   dropped: date={e.get('date')!r} prec={e.get('date_precision')!r} place={e.get('place')!r} conf={e.get('confidence')!r}")
        if kept:
            print(f"   KEPT   : date={kept.get('date')!r} prec={kept.get('precision')!r} place={kept.get('place')!r} conf={kept.get('confidence')!r} ({kept.get('event_id')})")
        else:
            print("   KEPT   : NONE -- person has no emitted fact of this type!")
