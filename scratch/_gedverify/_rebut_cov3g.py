import json,collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
EV=json.load(open('record/events.json',encoding='utf-8'))
emitted=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): emitted.add(f['event_id'])
owner={}
for p in pj:
    for e in p.get('events') or []: owner[e['event_id']]=p['id']
STD={'marriage','household','residence','occupation','migration','cause_of_death',
     'baptism','probate','census','military_service','birth','death','burial'}
lost=collections.defaultdict(set)
for e in EV:
    if e['event_id'] in emitted or e['type'] not in STD: continue
    if not (e.get('date') or e.get('place')): continue
    pid=owner.get(e['event_id'])
    if pid: lost[pid].add(e['type'])
print('distinct persons who lose >=1 standard-taggable, dated-or-placed fact in the .ged:', len(lost), 'of', len(pj))
print('total such facts lost:', sum(len(v) for v in lost.values()))
# a person with NOTHING but a name in the ged though the record holds facts
ged=open('record/hunter-knotts.ged',encoding='utf-8').read()
import re
blocks=dict()
for m in re.finditer(r'(?m)^0 @(P\d{4})@ INDI\n((?:[1-9] .*\n?)*)', ged):
    blocks[m.group(1)]=m.group(2)
bare=[pid for pid,b in blocks.items() if not re.search(r'^1 (BIRT|DEAT|BURI)',b,re.M)]
print('INDI records with no BIRT/DEAT/BURI at all:', len(bare))
bare_but_known=[pid for pid in bare if pid in lost]
print('  ...of which the record HAS a dated/placed standard fact for them:', len(bare_but_known), sorted(bare_but_known)[:12])
