import json
d = json.load(open('dna/gedmatch/GLOBAL_TREE_SURNAMES.json'))
k = d['Knott']
print('Knott entry type:', type(k))
if isinstance(k, dict):
    print('keys:', list(k.keys()))
    for kk, vv in k.items():
        if isinstance(vv, list):
            print(kk, 'len', len(vv))
        else:
            print(kk, '=', str(vv)[:300])
elif isinstance(k, list):
    print('len', len(k))
    for r in k[:15]:
        print(json.dumps(r)[:300])
