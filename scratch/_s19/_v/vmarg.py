# -*- coding: utf-8 -*-
import json
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = {p['pair_id']: p for p in d['pairs']}
for pid in ['nh1854-h576-balance#r1', 'kywb-i185-band#r1', 'nh1855-i237-heading#r2',
            'sh1851-h328-heading#r1', 'm322-father-name-fullres#r1',
            'jh1846-g218-close#r1']:
    p = P[pid]
    print('=' * 100)
    print(pid, '| verdict', p['hand_verdict'], '| marginal', p.get('marginal'))
    for a in sorted(p['answers'], key=lambda x: x['family']):
        print('--- %s (%d chars) ---' % (a['family'], len(a['answer'])))
        print(a['answer'])
    print('--- REASON:', p['hand_reason'])
print()
print('=== the 2 BOTH_UNRESOLVED pairs ===')
for p in d['pairs']:
    if p['hand_verdict'] == 'BOTH_UNRESOLVED':
        print(p['pair_id'], '|', p['hand_reason'])
