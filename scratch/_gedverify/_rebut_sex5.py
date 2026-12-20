import json,collections
P={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
E=json.load(open('record/events.json',encoding='utf-8'))
tiers=json.load(open('scratch/_gedverify/_rebut_tiers.json'))
par=[i for i,(t,s) in tiers.items() if t and t.startswith('1-parity')]
# who names each parity person as father_id / mother_id?
asfather=collections.defaultdict(list); asmother=collections.defaultdict(list)
for p in P.values():
    if p.get('father_id'): asfather[p['father_id']].append(p['id'])
    if p.get('mother_id'): asmother[p['mother_id']].append(p['id'])
c=collections.Counter()
for i in par:
    s=tiers[i][1]
    isf,ism=i in asfather, i in asmother
    if s=='M' and isf and not ism: c['SEX M and is father_id of >=1 child']+=1
    elif s=='F' and ism and not isf: c['SEX F and is mother_id of >=1 child']+=1
    elif not isf and not ism: c['parity person who parents nobody']+=1
    else: c['ROLE/SEX CONFLICT']+=1
for k,v in sorted(c.items()): print(f"  {k:42s} {v}")
# sourced parentage events naming these people as a parent
named=set()
for e in E:
    if e.get('type')!='parentage': continue
    if not e.get('source_ids'): continue
    for n in (e.get('parents') or []):
        named.add(n)
hit=sum(1 for i in par if P[i]['name'] in named)
print(f"  parity people named as a parent in a SOURCED parentage event: {hit}/{len(par)}")
print(f"  parity people whose own source_ids is non-empty: {sum(1 for i in par if P[i].get('source_ids'))}/{len(par)}")
