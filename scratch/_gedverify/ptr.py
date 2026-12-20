import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
P150=json.load(open('record/persons.json',encoding='utf-8'))
byid={p['id']:p for p in P}
ids=set(byid)
ids150={p.get('id') for p in P150}
print('joined ids',len(ids),'persons.json ids',len(ids150))
print('in joined not in persons.json:',sorted(ids-ids150))
print('in persons.json not in joined:',sorted(ids150-ids))

# dangling parent refs
dang=set()
for p in P:
    for k in ('father_id','mother_id'):
        v=p.get(k)
        if v and v not in ids: dang.add((p['id'],k,v))
print('dangling parent refs (joined):',sorted(dang))
dang2=set()
for p in P150:
    for k in ('father_id','mother_id'):
        v=p.get(k)
        if v and v not in ids150: dang2.add((p['id'],k,v))
print('dangling parent refs (persons.json 150):',len(dang2), sorted(dang2)[:20])

living=[p['id'] for p in P if p.get('living')]
print('living/suppressed:',living,[byid[i]['name'] for i in living])

# who are the living in the fam graph
pairs=collections.OrderedDict()
for p in P:
    f,m=p.get('father_id'),p.get('mother_id')
    if not (f or m): continue
    pairs.setdefault((f,m),[]).append(p['id'])
fid={k:f"F{i+1:04d}" for i,k in enumerate(pairs)}
for k,v in pairs.items():
    for r,side in ((k[0],'HUSB'),(k[1],'WIFE')):
        if r and byid.get(r,{}).get('living'): print(' living as',side,fid[k],r,byid[r]['name'])
    for c in v:
        if byid.get(c,{}).get('living'): print(' living as CHIL',fid[k],c,byid[c]['name'])
