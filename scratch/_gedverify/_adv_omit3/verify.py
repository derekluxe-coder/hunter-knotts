import json, re, collections, sys
R='record/'
events=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
ged=open(R+'hunter-knotts.ged',encoding='utf-8').read().split('\n')

print("events in record/events.json :", len(events))
ids=[e['event_id'] for e in events]
print("distinct event_ids           :", len(set(ids)))

# ---- which event_ids reach the .ged via an emitted BIRT/DEAT/BURI ----
# Emitter (build.py 336-344) writes 1 BIRT/DEAT/BURI only for non-living persons
# from p['birth'|'death'|'burial'], each of which carries the chosen event_id.
reach=set(); reach_by_tag=collections.Counter()
for p in pj:
    if p.get('living'): continue
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'):
            reach.add(f['event_id']); reach_by_tag[k]+=1
print("reachable event_ids          :", len(reach), dict(reach_by_tag))
missing=[e for e in events if e['event_id'] not in reach]
print("events with NO representation:", len(missing))
print()
c=collections.Counter(e['type'] for e in missing)
for t,n in c.most_common(): print(f"{n:5d}  {t}")
print("distinct types among missing :", len(c))
print()
# ---- absence of standard tags in the actual bytes ----
lvl1=collections.Counter(l.split(' ')[1] for l in ged if l.startswith('1 ') and len(l.split(' '))>1)
for t in ['BIRT','DEAT','BURI','MARR','CHR','BAPM','RESI','OCCU','IMMI','EMIG','CENS','PROB','EVEN','FACT','ASSO','NOTE','EVEN']:
    print(f"  level-1 {t}: {lvl1.get(t,0)}")
print("  anywhere-in-file CAUS:", sum(1 for l in ged if re.search(r'\bCAUS\b',l)))
print("  anywhere-in-file _MILT:", sum(1 for l in ged if '_MILT' in l))
