import json,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ps=json.load(open('record/persons.json',encoding='utf-8'))
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
noid=[p for p in ps if 'id' not in p]
print('persons.json len',len(ps),'entries missing id:',len(noid))
if noid: print('sample no-id entry:', json.dumps(noid[0],ensure_ascii=False)[:300])
sids={p['id'] for p in ps if 'id' in p}
print('joined not in persons.json:',[p['id'] for p in pj if p['id'] not in sids])
