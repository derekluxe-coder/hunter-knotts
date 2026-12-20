import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ids = ['P0021','P0035','P0050','P0057','P0079','P0082','P0083','P0148','P0181','P0182','P0191']
for f in ['record/persons.json','record/persons_joined.json']:
    d = json.load(open(f, encoding='utf-8'))
    rows = d if isinstance(d, list) else d.get('persons', d)
    idx = {r.get('id'): r for r in rows}
    print('====', f, ' n=', len(rows))
    for i in ids:
        r = idx.get(i)
        if not r: print('  ', i, 'MISSING'); continue
        keys = [k for k in r if 'nam' in k.lower() or k in ('given','surname','surn','nick')]
        print('  ', i, {k: r[k] for k in keys})
