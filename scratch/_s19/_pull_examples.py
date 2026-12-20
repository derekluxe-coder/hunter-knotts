# -*- coding: utf-8 -*-
import json
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
want = ['rt21-age#r1', 'rt23-line67-head#r1', 'in1917-cert104-header#r1',
        'm324-hh42-lines5-7#r1', 'in1917-cert104-parents#r1', 'kn1950-mon-l11#r1']
for p in d['pairs']:
    if p['pair_id'] in want:
        print('### ' + p['pair_id'] + '  [' + p['hand_verdict'] + ']')
        for a in p['answers']:
            print('%-6s %s' % (a['family'], a['answer']))
        print()
