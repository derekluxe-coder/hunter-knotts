import json,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
for i in ['P0096','P0127','P0166','P0167','P0168','P0170']:
    p=pj[i]
    print(i,'ahn',p['ahn'],'life_string',repr(p['life_string']),'page',('yes' if p.get('page') else 'no'),
          'birth',bool(p.get('birth')),'death',bool(p.get('death')),'buri',bool(p.get('burial')),
          'father',p['father_id'],'mother',p['mother_id'],'srcs',len(p.get('source_ids') or []),
          'evt_types',sorted({e.get('type') for e in (p.get('events') or [])}))
# children pointing at these as parent
kids=[q['id'] for q in pj.values() if q['father_id'] in ('P0096',) or q['mother_id'] in ('P0096',)]
print('children of P0096:',kids)
