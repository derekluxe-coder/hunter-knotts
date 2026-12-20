import json
d = json.load(open('dna/gedmatch/PEOPLE_MATCH_BOTH.json'))
print('type', type(d))
if isinstance(d, dict):
    print('keys', list(d.keys())[:20])
    for k, v in d.items():
        print(' ', k, type(v), len(v) if hasattr(v, '__len__') else '')
elif isinstance(d, list):
    print('len', len(d))
    print(json.dumps(d[0], indent=1)[:1200])
