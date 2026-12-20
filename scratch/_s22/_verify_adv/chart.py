import json

P = json.load(open('record/persons.json', encoding='utf-8'))
people = P if isinstance(P, list) else P.get('persons', P)
if isinstance(people, dict):
    people = list(people.values())

hits = []
for p in people:
    s = json.dumps(p)
    if 'utson' in s or 'utsen' in s or 'utchi' in s:
        hits.append(p)
print('persons with Hutson-ish:', len(hits))
for p in hits:
    nm = p.get('name') or p.get('display_name') or p.get('full_name')
    print('---', p.get('id'), '|', nm, '| ahn=', p.get('ahnentafel') or p.get('ahn'))
    for k in ['birth', 'death', 'birth_date', 'death_date', 'sex', 'father', 'mother', 'spouse', 'notes']:
        if k in p:
            print('     ', k, '=', str(p[k])[:300])
