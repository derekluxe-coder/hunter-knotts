import json, collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
ev={e['event_id']:e for e in json.load(open('record/events.json',encoding='utf-8'))}
# persons_joined carries the resolved join: p["events"]
owner={}
for p in pj:
    for e in p.get('events') or []:
        owner[e['event_id']]=p
print('events resolved to a person via persons_joined[].events:', len(owner), 'of', len(ev))
unowned=[k for k in ev if k not in owner]
print('unowned:', len(unowned), unowned[:10])

emitted={}
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): emitted[f['event_id']]=(p,k,f)

print()
print('=== same-type facts DROPPED for a person who DOES get that tag ===')
n=0
for eid,e in ev.items():
    t=e['type']
    if t not in ('birth','death','burial') or eid in emitted: continue
    p=owner.get(eid)
    kept=p.get(t) if p else None
    tag={'birth':'BIRT','death':'DEAT','burial':'BURI'}[t]
    if kept:
        n+=1
        same = (kept.get('date')==e.get('date') and kept.get('place')==e.get('place'))
        print(f"{eid} {t:7s} {p['id']} {p['name'][:40]!r}  CONFLICT={not same}")
        print(f"    dropped date={e.get('date')!r} place={e.get('place')!r} conf={e.get('confidence')!r}")
        print(f"    emitted date={kept.get('date')!r} place={kept.get('place')!r} conf={kept.get('confidence')!r} ({kept['event_id']})")
    else:
        reason = 'no date in event' if not e.get('date') else 'person living' if p and p.get('living') else '??'
        print(f"{eid} {t:7s} {p['id'] if p else None} {(p['name'][:40] if p else None)!r} -> person emits NO {tag} at all; reason: {reason}")
print('count that lost a best() contest to another emitted fact:', n)
