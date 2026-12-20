# -*- coding: utf-8 -*-
"""What a naive comparator scores against this ground truth, measured."""
import json, re, collections

d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
UNRES = ['unresolvable', 'unresolved', 'illegible', 'unreadable', 'not separable',
         'dont know', "don't know", 'cannot read', 'unknown']


def squash(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def naive(p):
    ss = [a['answer'] for a in p['answers']]
    un = [any(w in s.lower() for w in UNRES) for s in ss]
    if all(un):
        return 'BOTH_UNRESOLVED'
    if any(un):
        return 'ONE_SIDED'
    return 'SAME' if len({squash(s) for s in ss}) == 1 else 'DIFFERENT'


conf = collections.Counter()
for p in d['pairs']:
    conf[(p['hand_verdict'], naive(p))] += 1
n = sum(conf.values())
right = sum(v for (h, g), v in conf.items() if h == g)
print('pairs %d  naive correct %d (%.0f%%)' % (n, right, 100 * right / n))
print()
print('%-18s %-18s %s' % ('HAND', 'NAIVE', 'n'))
for (h, g), v in sorted(conf.items(), key=lambda x: -x[1]):
    flag = '' if h == g else ('   <-- UNSAFE' if g == 'SAME' else '   <-- wrong')
    print('%-18s %-18s %2d%s' % (h, g, v, flag))
print()
print('pairs the naive rule calls agreement (SAME) that are NOT SAME by hand:')
for p in d['pairs']:
    if naive(p) == 'SAME' and p['hand_verdict'] != 'SAME':
        print('  ', p['pair_id'], p['hand_verdict'])
print()
print("pairs the naive unresolved-word list mislabels because 'Dont Know' is document ink:")
for p in d['pairs']:
    if naive(p) == 'BOTH_UNRESOLVED' and p['hand_verdict'] != 'BOTH_UNRESOLVED':
        print('  ', p['pair_id'], '->hand', p['hand_verdict'], '| naive BOTH_UNRESOLVED')
print()
print('hand ONE_SIDED that the naive rule misses entirely (calls SAME/DIFFERENT):')
for p in d['pairs']:
    if p['hand_verdict'] == 'ONE_SIDED' and naive(p) not in ('ONE_SIDED',):
        print('  ', p['pair_id'], '-> naive', naive(p))
