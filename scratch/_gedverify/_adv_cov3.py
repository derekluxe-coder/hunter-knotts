import json, re, collections
R='record/'
ev=json.load(open(R+'events.json',encoding='utf-8'))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
ged=open(R+'hunter-knotts.ged',encoding='utf-8').read().split('\n')

# event ids actually reachable via an EMITTED BIRT/DEAT/BURI
reach=set(); living_drop=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'):
            if p.get('living'): living_drop.add(f['event_id'])
            else: reach.add(f['event_id'])
allids={e['event_id'] for e in ev}
missing=allids-reach
byid={e['event_id']:e for e in ev}
print('total events        :',len(ev))
print('reachable (emitted) :',len(reach))
print('NOT represented     :',len(missing))
print('of which suppressed by Living:',len(living_drop & missing))
c=collections.Counter(byid[i]['type'] for i in missing)
print('--- missing by type (all) ---')
for k,v in c.most_common(): print('%5d  %s'%(v,k))
print('distinct types in record:',len({e['type'] for e in ev}))

# tag presence in the .ged
print('--- level-1 tag counts in .ged ---')
t=collections.Counter()
for L in ged:
    m=re.match(r'^1 ([A-Z_]+)',L)
    if m: t[m.group(1)]+=1
for tag in ['BIRT','DEAT','BURI','MARR','CHR','BAPM','RESI','OCCU','IMMI','EMIG','CENS','PROB','EVEN','FACT','ASSO','NOTE','_MILT','CAUS']:
    print('%-6s %d'%(tag,t.get(tag,0)))
