import json,collections
tiers=json.load(open('scratch/_gedverify/_rebut_tiers.json'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
role={}; cur=None
for l in G:
    if l.startswith('0 @') and l.endswith(' FAM'): cur='FAM'
    elif l.startswith('0 '): cur=None
    elif cur=='FAM' and l[:8] in ('1 HUSB @','1 WIFE @'): role.setdefault(l.split('@')[1],set()).add(l[2:6])
tab=collections.Counter()
for i,(t,s) in tiers.items():
    if s is None: continue
    tab[(t,'FAM-role '+('/'.join(sorted(role[i])) if i in role else 'NONE'))]+=1
for k in sorted(tab): print(f"  {k[0]:16s} {k[1]:18s} {tab[k]}")
