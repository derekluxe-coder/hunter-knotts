# -*- coding: utf-8 -*-
import json
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
rows = pj if isinstance(pj,list) else pj.get('persons', pj)
# name ambiguity check
import collections
byname = collections.defaultdict(list)
for r in rows: byname[r.get('name')].append(r.get('id'))
for n in ['Joannes Georgius Werb','Nicolaus Klöffel','Maria Margaretha Bäumlein','Anna Brünner','Georgius Werb']:
    print(repr(n), byname.get(n))
print("--- fuzzy Kloffel/Werb ---")
for r in rows:
    n = r.get('name') or ''
    if 'löffel' in n or 'Werb' in n or 'äumlein' in n or 'rünner' in n:
        print(r['id'], repr(n), 'ahn=',r.get('ahn'),'father=',r.get('father_id'),'mother=',r.get('mother_id'),'marriage=',r.get('marriage'),'role=',repr(r.get('role')))
