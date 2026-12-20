import json
d = json.load(open('dna/gedmatch/segments_20260919.json'))
segs = d['segments']
for k in ('A898205', 'A310366'):
    rows = [s for s in segs if s[0] == k]
    print('===', k, rows[0][7] if rows else '?', 'rows', len(rows))
    tot = 0.0
    for s in rows:
        print('   chr', s[2], int(s[3]), int(s[4]), 'cM', s[5], 'snps', s[6], 'email', s[9])
        tot += float(s[5])
    print('   sum cM', round(tot, 2))
print()
# duplicate-signature scan across whole one-to-many pool
om = json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']
from collections import defaultdict
sig = defaultdict(list)
for x in om:
    sig[(x['shared_cm'], x['largest'], x['x_shared_cm'], round(x['gen'], 5))].append((x['kit_num'], x['name'], x['email']))
dups = {k: v for k, v in sig.items() if len(v) > 1}
print('distinct quantitative signatures shared by more than one kit:', len(dups))
print('kits involved:', sum(len(v) for v in dups.values()), 'of', len(om))
EOF = None
