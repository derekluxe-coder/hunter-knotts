import json, collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in pj}
# replicate build.py lines 266-281 exactly
famkey,famrec={},[]
for p in pj:
    f,m=p.get('father_id'),p.get('mother_id')
    if not (f or m): continue
    k=(f,m)
    if k not in famkey:
        famkey[k]=f"F{len(famrec)+1:04d}"
        famrec.append({'id':famkey[k],'husb':f,'wife':m,'chil':[]})
    famrec[[r['id'] for r in famrec].index(famkey[k])]['chil'].append(p['id'])
fams={}
for r in famrec:
    for role in ('husb','wife'):
        if r[role]: fams.setdefault(r[role],[]).append(r['id'])
print('FAM records rebuilt:',len(famrec))
withm=[p for p in pj if p.get('marriage')]
print('persons with marriage fact:',len(withm))
placeable=[];orphan=[];ambig=[]
for p in withm:
    fl=fams.get(p['id'],[])
    if len(fl)==0: orphan.append(p)
    elif len(fl)==1: placeable.append((p,fl[0]))
    else: ambig.append((p,fl))
print('  in exactly one FAM (placeable):',len(placeable))
print('  in >1 FAM (ambiguous):',len(ambig))
print('  in NO FAM (unplaceable):',len(orphan))
# how many DISTINCT FAM records would get a MARR (spouses share a family)
famhit=collections.Counter(f for _,f in placeable)
print('  distinct FAM ids receiving a MARR:',len(famhit))
print('  FAMs where BOTH spouses carry a marriage fact:',sum(1 for f,c in famhit.items() if c>1))
print()
print('UNPLACEABLE (no FAM at all):')
for p in sorted(orphan,key=lambda x:x['id']):
    print('  ',p['id'],p['name'],'|',p['marriage']['date'],'|',p['marriage'].get('place'))
print()
print('sample placeable:')
for p,f in sorted(placeable,key=lambda x:x[1])[:6]:
    m=p['marriage']
    print('  ',f,p['id'],p['name'],'|',m['date'],'|',m.get('place'),'| srcs',len(m.get('sources') or []))
