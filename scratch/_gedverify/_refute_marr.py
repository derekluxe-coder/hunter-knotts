import json, re, collections
R='record/'
ev=json.load(open(R+'events.json',encoding='utf-8'))
if isinstance(ev,dict): ev=ev.get('events',ev)
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
ps=json.load(open(R+'persons.json',encoding='utf-8'))
print('events.json total:',len(ev))
kinds=collections.Counter(e.get('type') or e.get('kind') for e in ev)
for k,v in sorted(kinds.items(), key=lambda x:-x[1]): print('  ',k,v)
marr=[e for e in ev if (e.get('type') or e.get('kind'))=='marriage']
print('marriage events:',len(marr),
      '| with date:',sum(1 for e in marr if e.get('date')),
      '| with place:',sum(1 for e in marr if e.get('place')),
      '| with sources:',sum(1 for e in marr if e.get('source_ids')))
withm=[p for p in pj if p.get('marriage')]
print('persons_joined with marriage fact:',len(withm))
print('  of those with date:',sum(1 for p in withm if p['marriage'].get('date')))
print('  confidences:',collections.Counter(p['marriage'].get('confidence') for p in withm))
# GED side
txt=open(R+'hunter-knotts.ged',encoding='utf-8').read().split('\n')
tagcount=collections.Counter()
cur=None
fam={}; curid=None
for i,ln in enumerate(txt,1):
    if not ln: continue
    pp=ln.split(' ')
    if pp[0]=='0':
        cur=pp[2] if len(pp)>2 else pp[1]
        curid=pp[1].strip('@') if len(pp)>2 else None
        if cur=='FAM': fam[curid]={'husb':None,'wife':None,'chil':[],'tags':[],'line':i}
        continue
    if pp[0]=='1': tagcount[pp[1]]+=1
    if cur=='FAM' and curid in fam:
        fam[curid]['tags'].append(pp[1])
        if pp[1]=='HUSB': fam[curid]['husb']=pp[2].strip('@')
        if pp[1]=='WIFE': fam[curid]['wife']=pp[2].strip('@')
        if pp[1]=='CHIL': fam[curid]['chil'].append(pp[2].strip('@'))
print('GED level-1 tags:',dict(tagcount))
print('GED MARR as a tag anywhere:',sum(1 for ln in txt if re.match(r'^\d+ MARR\b',ln)))
print('FAM count:',len(fam),'distinct subtags in FAM:',collections.Counter(t for f in fam.values() for t in f['tags']))
mj={p['id']:p['marriage'] for p in pj if p.get('marriage')}
hit=[fid for fid,f in fam.items() if (f['husb'] in mj and mj[f['husb']].get('date')) or (f['wife'] in mj and mj[f['wife']].get('date'))]
print('FAM records with >=1 spouse holding a DATED marriage fact:',len(hit))
both=[fid for fid,f in fam.items() if f['husb'] in mj and f['wife'] in mj]
print('FAM with BOTH spouses holding a marriage fact:',len(both))
p10=[p for p in pj if p['id']=='P0010']
print('P0010:',p10[0]['name'] if p10 else None, p10[0].get('marriage') if p10 else None)
f5=fam.get('F0005'); print('F0005 record:',f5)
