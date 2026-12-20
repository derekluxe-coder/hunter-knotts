import json
d = json.load(open('dna/gedmatch/TREE_6214816_20260920.json'))
ppl = d['people']
print('sample record:')
print(json.dumps(ppl[0], indent=1))
print()
hits = [p for p in ppl if 'knott' in json.dumps(p).lower()]
print('records containing "knott" (case-insensitive):', len(hits))
for h in hits:
    print(json.dumps(h, indent=1))
print()
ids = [p.get('indi') or p.get('id') or p.get('indiv_id') for p in ppl]
print('I5856 present:', 'I5856' in [str(i) for i in ids])
print()
# second tree
e = json.load(open('dna/gedmatch/TREE_8014119_20260920.json'))
print('=== TREE 8014119 keys:', list(e.keys()) if isinstance(e, dict) else type(e))
