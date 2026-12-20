import json

p = json.load(open('record/persons.json'))
rows = p if isinstance(p, list) else p.get('persons', p)
if isinstance(rows, dict):
    rows = list(rows.values())

hits = []
for r in rows:
    if not isinstance(r, dict):
        continue
    blob = json.dumps(r).lower()
    if 'crumpler' in blob or ('jones' in blob and 'matthew' in blob) or ('jones' in blob and 'mathew' in blob):
        hits.append(r)

print('candidate rows:', len(hits))
for r in hits:
    print('=' * 70)
    print(json.dumps(r, indent=1)[:2200])
