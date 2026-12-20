import json,re,collections
A='scratch/_gedverify/_audited_59bd9eb.ged'   # md5 59bd9ebf... = the audited artifact
g=open(A,encoding='utf-8').read().splitlines()
print("QUAY tags:",sum(1 for l in g if re.match(r'^\d+ QUAY',l)),
      " NOTE tags:",sum(1 for l in g if re.match(r'^\d+ NOTE',l)),
      " MARR tags:",sum(1 for l in g if re.match(r'^\d+ MARR',l)))
fam=collections.Counter(); cur=None
for l in g:
    if re.match(r'^0 @F\d+@ FAM',l): cur=1
    elif re.match(r'^0 ',l): cur=None
    elif cur and l.startswith('1 '): fam[l.split()[1]]+=1
print("level-1 tags across all 65 FAM:",dict(fam))
pj=json.load(open('record/persons_joined.json'))
fc=collections.Counter(); who=set()
for p in pj:
    for k in ('birth','death','burial'):
        b=p.get(k)
        if b and b.get('date'):
            fc[b.get('confidence')]+=1
            if not str(b.get('confidence')).startswith('CONFIRMED'): who.add(tuple(p['ahn']))
print("emitted fact grades:",dict(fc)," non-CONFIRMED facts:",sum(v for k,v in fc.items() if not str(k).startswith('CONFIRMED')),"over",len(who),"individuals")
p150=json.load(open('record/persons.json'))
print("persons.json graded:",sum(1 for x in p150 if x.get('confidence')),"of",len(p150),
      " (finding claims 117)  grades:",dict(collections.Counter(x.get('confidence') for x in p150)))
print("ahn 1 Derek Michael Hunter grade:",[x['confidence'] for x in p150 if x['name'].startswith('Derek Michael')][0])
r=[x for x in p150 if 23 in (x.get('ahn') or [])][0]
i=' '.join(r['notes']).find('LEAD')
print("ahn23 person-grade provenance:",repr(' '.join(r['notes'])[i-30:i+60]))
