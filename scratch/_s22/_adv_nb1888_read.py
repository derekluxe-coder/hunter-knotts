import json, os

p = 'scratch/_s22/nb1888/nafc_index_stephens_1888.json'
d = json.load(open(p, encoding='utf-8'))
print('TOP KEYS:', list(d.keys()))
res = d.get('results')
print('n results:', len(res) if res is not None else None)
print(json.dumps(d, indent=2)[:12000])
