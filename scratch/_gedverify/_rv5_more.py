import json,re,collections,os
ev=json.load(open('record/events.json',encoding='utf-8'))
par=[e for e in ev if e.get('type')=='parentage']
print('parentage events:',len(par),
      ' with source_ids:',len([e for e in par if e.get('source_ids')]),
      ' with quote:',len([e for e in par if e.get('quote')]))
G=open('scratch/_gedverify/audited.ged',encoding='utf-8').read()
# every FAM record body, check for any SOUR
bodies=re.findall(r'^0 @F\d+@ FAM\n((?:[1-9].*\n)*)',G,re.M)
print('FAM records parsed:',len(bodies),' containing SOUR:',len([b for b in bodies if 'SOUR' in b]))
print('tags ever seen inside FAM:',sorted({l.split(' ')[1] for b in bodies for l in b.strip().split('\n')}))
# version check of persons_joined
for path in ['record/persons_joined.json','scratch/_gedverify/live_pj.json']:
    if os.path.exists(path):
        pj=json.load(open(path,encoding='utf-8'))
        rec={(p['id'],s) for p in pj for s in (p.get('source_ids') or [])}
        print(f'{path}: persons={len(pj)} links={len(rec)}')
