import json, io, re

def load(p):
    try:
        return json.load(io.open(p, encoding='utf-8'))
    except Exception as e:
        print('ERR', p, e)
        return None

P = load('record/persons.json')
if isinstance(P, dict):
    cand = P.get('persons') or P.get('people') or list(P.values())
else:
    cand = P
print('persons container type:', type(P), 'n=', len(cand) if hasattr(cand, '__len__') else '?')

flat = []
def walk(o):
    if isinstance(o, dict):
        s = json.dumps(o, ensure_ascii=False)
        if re.search(r'felinda', s, re.I):
            flat.append(o)
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)

walk(P)
seen = set()
for o in flat:
    s = json.dumps(o, ensure_ascii=False)
    if len(s) > 2500:
        continue
    if s in seen:
        continue
    seen.add(s)
    print('-' * 70)
    print(s[:2200])
