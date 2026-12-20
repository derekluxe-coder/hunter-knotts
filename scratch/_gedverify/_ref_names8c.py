# -*- coding: utf-8 -*-
import json, io
targets = ['P0021','P0035','P0050','P0057','P0079','P0082','P0083','P0148','P0181','P0182','P0191']
for path in [r'record\persons.json', r'record\persons_joined.json']:
    d = json.load(io.open(path, encoding='utf-8'))
    ppl = d['persons'] if isinstance(d, dict) and 'persons' in d else d
    if isinstance(ppl, dict): ppl = list(ppl.values())
    idx = {}
    for p in ppl:
        idx[p.get('id')] = p
    print('=== %s  (%d persons)  keys=%s' % (path, len(ppl), sorted(ppl[0].keys())))
    for t in targets:
        p = idx.get(t)
        if p is None:
            print('  %s  MISSING' % t); continue
        keys = [k for k in p.keys() if 'nam' in k.lower() or k in ('given','surname','nick','nickname','maiden')]
        print(u'  %s  %s' % (t, {k: p[k] for k in keys}))
    print()
