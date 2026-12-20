import json, glob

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

def one(v):
    return (v or [''])[0] if v else ''

for p in ['scratch/_s22/_adv_nafc_pg1.json', 'scratch/_s22/_adv_nafc_pg2.json']:
    d = json.loads(open(p, encoding='utf-8', errors='replace').read())
    res = d['results']
    ds = []
    for r in res:
        m = meta(r)
        ds.append(one(m.get('Date')))
    print('=====', p, 'n=', len(res), 'total=', d.get('totalResults'))
    print('  first date:', ds[0], ' last date:', ds[-1])
    hits = []
    for r in res:
        m = meta(r)
        pm = ' | '.join([x for x in (m.get('Persons Mentioned') or []) if x])
        dt = one(m.get('Date'))
        if '1905' in dt and 'stephens' in pm.lower():
            hits.append(r)
        # capture exact target
        if 'Mrs. William H' in pm and 'Stephens' in pm:
            print('  MRS WM H HIT id=%s date=%s paper=%s title=%s p=%s c=%s persons=%s' % (
                r.get('id'), dt, one(m.get('Newspaper')), one(m.get('Article Title')),
                one(m.get('Page')), one(m.get('Column')), pm))
            print('     ALL META:', json.dumps(m, ensure_ascii=False))
    print('  1905 stephens entries:', len(hits))
    for r in hits:
        m = meta(r)
        print('    id=%s | %s | %s | %s | p%s c%s | %s' % (
            r.get('id'), one(m.get('Date')), one(m.get('Newspaper')),
            one(m.get('Article Title')), one(m.get('Page')), one(m.get('Column')),
            ' | '.join([x for x in (m.get('Persons Mentioned') or []) if x])))
