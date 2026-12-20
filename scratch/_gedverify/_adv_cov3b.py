import json, collections
R='record/'
ev=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
byid={e['event_id']:e for e in ev}
reach=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id') and not p.get('living'): reach.add(f['event_id'])
missing=set(byid)-reach

# --- claim A: dropped birth/death/burial events -- who do they belong to?
name2p={p['name']:p for p in pj}
ahn2p={}
for p in pj:
    for a in (p.get('ahn') or []): ahn2p[a]=p
print('=== dropped BIRT/DEAT/BURI-class events ===')
for t in ('birth','death','burial'):
    for i in sorted(missing):
        e=byid[i]
        if e['type']!=t: continue
        p=name2p.get(e.get('person_name')) or ahn2p.get(e.get('person_ahn'))
        has = {k:bool(p and p.get(k)) for k in ('birth','death','burial')} if p else None
        print(f"{i} {t:8s} ahn={e.get('person_ahn')} {e.get('person_name')!r} date={e.get('date')!r} place={(e.get('place') or '')[:30]!r} person_found={bool(p)} person_has_{t}={has[t] if has else None}")
print()
# --- claim B: parentage events have source_ids AND quote
par=[byid[i] for i in missing if byid[i]['type']=='parentage']
print('parentage missing:',len(par),
      'with source_ids:',sum(1 for e in par if e.get('source_ids')),
      'with quote:',sum(1 for e in par if (e.get('quote') or '').strip()),
      'with date:',sum(1 for e in par if e.get('date')),
      'with place:',sum(1 for e in par if e.get('place')))
# --- claim C: household events have date AND place
hh=[byid[i] for i in missing if byid[i]['type']=='household']
print('household missing:',len(hh),'with date AND place:',sum(1 for e in hh if e.get('date') and e.get('place')))
mar=[byid[i] for i in missing if byid[i]['type']=='marriage']
print('marriage missing:',len(mar),'with date:',sum(1 for e in mar if e.get('date')),'with place:',sum(1 for e in mar if e.get('place')))
