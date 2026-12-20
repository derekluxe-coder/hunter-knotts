# -*- coding: utf-8 -*-
"""Is the multi-field delimiter a FAMILY habit or a per-band improvisation?"""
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
fam = collections.defaultdict(collections.Counter)
agree = collections.Counter()
for p in pairs:
    got = {}
    for a in p['answers']:
        got[a['family']] = primary(a['answer'])
        fam[a['family']][primary(a['answer'])] += 1
    agree['same delimiter' if len(set(got.values())) == 1 else 'different delimiter'] += 1

print('multi-field pairs:', len(pairs))
for f in ('opus', 'fable'):
    print(f, dict(fam[f]))
print(dict(agree))

# per-family label style
LAB = [('markdown bold', r'\*\*'), ('Label: value', r'\b[A-Z][a-z]+ ?: '),
       ('value then label', r'\d+ (?:Years|Months|Days)'),
       ('line N: prefix', r'line \d+\s*[:\-]'), ('[N] prefix', r'\[\d+\]')]
for name, pat in LAB:
    print('%-18s' % name, {f: sum(1 for p in d['pairs'] for a in p['answers']
                                  if a['family'] == f and re.search(pat, a['answer']))
                           for f in ('opus', 'fable')})
