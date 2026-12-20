import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
P150=json.load(open('record/persons.json',encoding='utf-8'))
assert len(P)>=150
mis=[i for i in range(150) if P[i]['name']!=P150[i]['name'] or P[i]['ahn']!=P150[i]['ahn']]
print('positional alignment mismatches in first 150:',mis)
leg2new={}
for i in range(150):
    lid=P150[i].get('id')
    if lid: leg2new[lid]=P[i]['id']
print('legacy ids mapped:',len(leg2new))
byid={p['id']:p for p in P}
bad=[]
unmapped=[]
for i in range(150):
    src,dst=P150[i],P[i]
    for k in ('father_id','mother_id'):
        v=src.get(k)
        if not v: continue
        exp=leg2new.get(v,v)
        if v not in leg2new and v.startswith('I'): unmapped.append((dst['id'],k,v))
        if dst.get(k)!=exp:
            bad.append((dst['id'],dst['name'],k,'persons.json says',v,'->',exp,
                        byid.get(exp,{}).get('name','<unmapped>'),'| ged says',dst.get(k),byid.get(dst.get(k),{}).get('name')))
print('unmapped legacy parent refs:',len(unmapped),unmapped[:10])
print('PARENT LINK OVERRIDES (persons.json vs joined):',len(bad))
for b in bad: print('  ',b)
# also persons.json entries that HAVE a parent in persons.json but joined dropped it
drop=[(P[i]['id'],P[i]['name'],k) for i in range(150) for k in ('father_id','mother_id') if P150[i].get(k) and not P[i].get(k)]
print('dropped parent links:',len(drop),drop)
add=[(P[i]['id'],P[i]['name'],k,P[i].get(k)) for i in range(150) for k in ('father_id','mother_id') if not P150[i].get(k) and P[i].get(k)]
print('added parent links (from ahn arithmetic):',len(add))
for a in add[:60]: print('   ',a, byid[a[3]]['name'])
