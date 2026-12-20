import json, re

d = json.load(open('record/persons.json', encoding='utf-8'))
ppl = d if isinstance(d, list) else d.get('persons', d)
if isinstance(ppl, dict):
    ppl = list(ppl.values())

hits = []
for p in ppl:
    s = json.dumps(p)
    if re.search(r'Barnab', s, re.I) or (re.search(r'Harriet', s, re.I) and re.search(r'Moore', s, re.I)):
        hits.append(p)

print("MATCHING PERSON RECORDS:", len(hits))
for p in hits:
    print("-" * 70)
    print(json.dumps(p, indent=1)[:2200])
