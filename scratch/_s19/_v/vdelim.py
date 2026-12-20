# -*- coding: utf-8 -*-
"""INDEPENDENT reimplementation of the primary-delimiter histogram claim."""
import json, re, collections

d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
CAND = [('pipe', r' \| '), ('slash', r' / '), ('semicolon', r' ?; '),
        ('emdash', r' [—–] '), ('dash', r' - '), ('comma', r', ')]


def primary(s):
    best, n = 'none', 0
    for name, pat in CAND:
        k = len(re.findall(pat, s))
        if k > n:
            best, n = name, k
    return best


pairs = [p for p in d['pairs'] if p['multi_field']]
print('multi-field pairs:', len(pairs))
fam = collections.defaultdict(collections.Counter)
diff = 0
for p in pairs:
    got = {a['family']: primary(a['answer']) for a in p['answers']}
    for f, v in got.items():
        fam[f][v] += 1
    if len(set(got.values())) > 1:
        diff += 1
for f in ('opus', 'fable'):
    print(f, dict(fam[f].most_common()), 'sum', sum(fam[f].values()))
print('pairs where primary delimiter DIFFERS:', diff, 'of', len(pairs),
      str(round(100.0 * diff / len(pairs))) + '%')
