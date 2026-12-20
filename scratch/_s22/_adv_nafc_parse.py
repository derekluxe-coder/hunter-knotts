import json, io, sys

p = 'scratch/_s22/_adv_nafc_raw.html'
raw = open(p, encoding='utf-8', errors='replace').read()
d = json.loads(raw)
print('TOP-LEVEL KEYS:', list(d.keys()))
for k in d.keys():
    if k != 'results':
        v = d[k]
        print('  ', k, '=', (str(v)[:300]))
res = d.get('results', [])
print('N RESULTS IN THIS RESPONSE:', len(res))

def meta(r):
    out = {}
    md = r.get('metadata') or {}
    for group, items in md.items():
        for it in items:
            fn = it.get('fieldName')
            v = it.get('value')
            if isinstance(v, dict):
                v = v.get('name')
            if isinstance(v, list):
                v = '; '.join([x.get('name') if isinstance(x, dict) else str(x) for x in v])
            out.setdefault(fn, []).append(v)
    return out

dates = []
for r in res:
    m = meta(r)
    dt = (m.get('Date') or [''])[0]
    dates.append(dt)
print('FIRST DATE:', dates[0] if dates else None)
print('LAST  DATE:', dates[-1] if dates else None)

# any 1905?
y1905 = [r for r in res if '1905' in json.dumps(r)]
print('RESULTS MENTIONING 1905:', len(y1905))

# any Stephens person mentioned?
steph = []
for r in res:
    m = meta(r)
    pm = ' | '.join([x for x in (m.get('Persons Mentioned') or []) if x])
    if 'stephens' in pm.lower():
        steph.append((r.get('id'), (m.get('Date') or [''])[0], (m.get('Newspaper') or [''])[0],
                      (m.get('Article Title') or [''])[0], (m.get('Page') or [''])[0],
                      (m.get('Column') or [''])[0], pm))
print('RESULTS WITH A "Stephens" IN Persons Mentioned:', len(steph))
for s in steph[:25]:
    print('   ', s)
