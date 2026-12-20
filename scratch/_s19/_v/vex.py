# -*- coding: utf-8 -*-
"""Are the 6 'examples_verbatim' actually verbatim? Print the real strings."""
import json
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = {p['pair_id']: p for p in d['pairs']}
WANT = ['rt21-age#r1', 'rt23-line67-head#r1', 'in1917-cert104-header#r1',
        'in1917-cert104-parents#r1', 'm324-hh42-lines5-7#r1', 'kn1950-mon-l11#r1',
        'm321-father-name#r1', 'rt23-line68-wife#r1', 'rt23-line71-joseph#r1',
        'bc1908-father-name#r1', 'nh1854-h575-heading#r1', 'cen1910-head-name#r1',
        'm1871-return-date#r1', 'rt21-burial#r1', 'nh1854-h576-balance#r2',
        'nh1854-h576-certificate#r2', 'm324-hh42-line5#r1',
        'in1917-cert104-identity#r1', 'm324-hh42-line5#r1']
seen = set()
for pid in WANT:
    if pid in seen:
        continue
    seen.add(pid)
    p = P.get(pid)
    if p is None:
        print('!! MISSING PAIR', pid)
        continue
    print('=' * 100)
    print(pid, '| hand_verdict =', p['hand_verdict'], '| marginal =', p.get('marginal'),
          '| impossible =', p.get('impossible_without_declared_fields'))
    for a in sorted(p['answers'], key=lambda x: x['family']):
        print('  [%s] %r' % (a['family'], a['answer']))
    print('  REASON:', p['hand_reason'])
