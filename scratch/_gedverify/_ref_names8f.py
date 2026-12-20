# -*- coding: utf-8 -*-
import json, io
d = json.load(io.open(r'record\persons_joined.json', encoding='utf-8'))
ppl = d['persons'] if isinstance(d, dict) and 'persons' in d else d
idx = {p['id']: p for p in ppl}
for t in ['P0182','P0148','P0191','P0181']:
    p = idx[t]
    print(u'--- %s  name=%r' % (t, p['name']))
    for k in ('kin_raw','notes','life_string','page'):
        v = p.get(k)
        if v: print(u'    %s = %r' % (k, v))
    print()
# what codepoint is the dash?
n = idx['P0182']['name']
print('codepoints of P0182 name:', [(c, hex(ord(c))) for c in n if ord(c) > 127])
