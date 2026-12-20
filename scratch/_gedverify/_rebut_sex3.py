import json,collections
P={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
tiers=json.load(open('scratch/_gedverify/_rebut_tiers.json'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
# map HUSB/WIFE roles from FAM records
role={}; cur=None
for l in G:
    if l.startswith('0 @') and l.endswith(' FAM'): cur='FAM'
    elif l.startswith('0 '): cur=None
    elif cur=='FAM' and l.startswith('1 HUSB @'): role.setdefault(l.split('@')[1],set()).add('HUSB')
    elif cur=='FAM' and l.startswith('1 WIFE @'): role.setdefault(l.split('@')[1],set()).add('WIFE')
par=[i for i,(t,s) in tiers.items() if t and t.startswith('1-parity')]
print("parity-derived people:",len(par))
c=collections.Counter()
bad=[]
for i in par:
    t,s=tiers[i]; r=role.get(i,set())
    if not r: c['NO HUSB/WIFE role in any FAM']+=1; continue
    exp={'M':'HUSB','F':'WIFE'}[s]
    if r=={exp}: c[f'role {exp} agrees with SEX {s}']+=1
    else: c['ROLE CONTRADICTS SEX']+=1; bad.append((i,s,r))
for k,v in sorted(c.items()): print(f"  {k:36s} {v}")
print("contradictions:",bad)
# do the parity people have documentary source_ids at all?
sc=collections.Counter()
for i in par:
    sc['has source_ids' if P[i].get('source_ids') else 'NO source_ids']+=1
print(" ",dict(sc))
