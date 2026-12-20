import json, io, re

def walkfind(o, pat, out, depth=0):
    if isinstance(o, dict):
        s = json.dumps(o, ensure_ascii=False)
        if re.search(pat, s, re.I) and len(s) < 4000:
            out.append(s)
            return
        for v in o.values():
            walkfind(v, pat, out)
    elif isinstance(o, list):
        for v in o:
            walkfind(v, pat, out)

for path in ['record/persons.json', 'record/events.json', 'record/conflicts.json']:
    print('=' * 78)
    print('FILE:', path)
    d = json.load(io.open(path, encoding='utf-8'))
    out = []
    walkfind(d, r'felinda', out)
    seen = set()
    for s in out:
        if s in seen:
            continue
        seen.add(s)
        print('-' * 70)
        print(s[:2600])
