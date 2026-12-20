import json
PJ={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
Praw=json.load(open('record/persons.json',encoding='utf-8'))
P={p.get('id'):p for p in Praw if isinstance(p,dict)}
print('persons.json ids present:',sum(1 for p in Praw if p.get('id')),'of',len(Praw))
for pid in ['P0170','P0166','P0167','P0168','P0127','P0128','P0048','P0139']:
    r=PJ.get(pid)
    print('='*70)
    print(pid,'in persons.json:',pid in P,' in joined:',r is not None)
    if r:
        for k in ('name','ahn','father_id','mother_id','life_string','confidence','notes','source_ids','sourced','events'):
            if k in r: print('  ',k,'=',repr(r[k])[:400])
