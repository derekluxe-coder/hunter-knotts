import json, collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
ev=json.load(open('record/events.json',encoding='utf-8'))
ids={p['id'] for p in pj}
emitted=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): emitted.add(f['event_id'])

nop=[e for e in ev if not e.get('person_id')]
print('events with NO person_id at all:', len(nop), '/', len(ev))
print('  their types:', collections.Counter(e['type'] for e in nop).most_common())
bad=[e for e in ev if e.get('person_id') and e['person_id'] not in ids]
print('events whose person_id is not a person:', len(bad))

missing=[e for e in ev if e['event_id'] not in emitted]
m_nop=[e for e in missing if not e.get('person_id')]
print()
print('of the', len(missing), 'unrepresented events,', len(m_nop), 'have NO person_id (nothing to hang them on)')
print('leaving', len(missing)-len(m_nop), 'that are attached to a real person')
print(collections.Counter(e['type'] for e in missing if e.get('person_id')).most_common())

# The claim: 15 birth/death/burial "lost the best() contest"
print()
print('--- best() contest check ---')
import itertools
ev_by_person={}
for e in ev: ev_by_person.setdefault(e.get('person_id'),[]).append(e)
for kind in ('birth','death','burial'):
    cand=[e for e in ev if e['type']==kind and e.get('person_id') in ids]
    per=collections.Counter(e['person_id'] for e in cand)
    multi={k:v for k,v in per.items() if v>1}
    print(kind, ': person-linked events =', len(cand), '; persons with >1 =', len(multi), multi)
