import json
p = json.load(open(r'record/persons.json', encoding='utf-8'))
if isinstance(p, dict):
    items = p.get('persons', p)
else:
    items = p
if isinstance(items, dict):
    items = list(items.values())
print('persons count', len(items))
hits = []
for r in items:
    s = json.dumps(r, ensure_ascii=False)
    if 'Garner' in s or 'Gardner' in s or 'Ratliff' in s or 'Ratcliff' in s:
        hits.append(r)
print('matching persons:', len(hits))
for r in hits:
    print(json.dumps(r, ensure_ascii=False, indent=1))
    print('---')
