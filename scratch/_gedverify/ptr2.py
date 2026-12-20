import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
P150=json.load(open('record/persons.json',encoding='utf-8'))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
byid={p['id']:p for p in P}
ids=set(byid)
print('joined',len(P),'ids unique',len(ids))
withid=[p for p in P150 if p.get('id')]
print('persons.json entries carrying an explicit id:',len(withid))
print('  sample ids:',[p['id'] for p in withid[:6]])
print('  any non-P ids:',[p['id'] for p in withid if not re.fullmatch(r'P\d{4}',p['id'])][:10])
print('persons.json father_id styles:',collections.Counter(('I' if (p.get('father_id') or '').startswith('I') else ('P' if (p.get('father_id') or '').startswith('P') else 'none')) for p in P150))
print('persons.json mother_id styles:',collections.Counter(('I' if (p.get('mother_id') or '').startswith('I') else ('P' if (p.get('mother_id') or '').startswith('P') else 'none')) for p in P150))
# dangling in joined
dang=[(p['id'],k,p[k]) for p in P for k in ('father_id','mother_id') if p.get(k) and p[k] not in ids]
print('DANGLING parent refs in persons_joined:',len(dang))
for d in dang[:40]: print('   ',d, byid[d[0]]['name'])
