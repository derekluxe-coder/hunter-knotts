import json, io, sys

p = 'scratch/_s22/_adv_nb1888/claimurl.html'
d = json.load(io.open(p, encoding='utf-8'))
print('TOP KEYS:', list(d.keys()))
res = d.get('results', [])
print('TOTAL in results array:', len(res))
for k in d.keys():
    if k != 'results':
        print('  ', k, '=', json.dumps(d[k])[:300])
print('=' * 70)


def mget(md, key, sub='value'):
    out = []
    for e in md.get(key, []) or []:
        v = e.get('value')
        if isinstance(v, dict):
            out.append(v.get('name'))
        else:
            out.append(v)
    return out


for r in res:
    md = r.get('metadata', {}) or {}
    print('id=%s | date=%s | name=%r' % (r.get('id'), r.get('date'), r.get('name')))
    print('   paper   :', mget(md, 'publisher'))
    print('   title   :', mget(md, 'title'))
    print('   datefld :', mget(md, 'date'))
    print('   people  :', mget(md, 'people_mentioned'))
    print('   notes   :', [(e.get('fieldName'), e.get('value')) for e in md.get('notes', []) or []])
    print('   uid     :', mget(md, 'unique_id'))
    print('   summary :', json.dumps(md.get('summary'))[:500])
    print('   OTHERMD :', [k for k in md.keys()])
    print('   assets  :', len(r.get('assets') or []), '| ancestors:', r.get('ancestors'))
    print('-' * 60)
