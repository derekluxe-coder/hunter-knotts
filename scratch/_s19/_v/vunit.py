# -*- coding: utf-8 -*-
import json, re, collections, datetime
runs = json.load(open('scratch/vision_test/engine/runs.json', encoding='utf-8'))
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = d['pairs']
by = {r['run_id']: r for r in runs}

print('=== is the ROUND definition actually enforced? ===')
print('runs with a target_spec at all: %d of %d' % (
    sum(1 for r in runs if r.get('target_spec')), len(runs)))
nospec = [a['run_id'] for p in P for a in p['answers'] if not by[a['run_id']].get('target_spec')]
print('answers in the 83 pairs whose run has NO target_spec:', len(nospec), 'of 166')
print('pairs with target_spec None:', [p['pair_id'] for p in P if not p['target_spec']])

print()
print('--- do the two runs in a pair ever differ on image/base (fields the key IGNORES)? ---')
bad = []
for p in P:
    specs = [by[a['run_id']].get('target_spec') or {} for a in p['answers']]
    imgs = {s.get('image') for s in specs}
    bases = {s.get('base') for s in specs}
    if len(imgs) > 1 or len(bases) > 1:
        bad.append((p['pair_id'], imgs, bases))
print('pairs whose two answers came from DIFFERENT image/base:', len(bad))
for x in bad:
    print('   ', x)

print()
print('--- within a multi-round target, do rounds differ only by time (not by spec)? ---')
tg = collections.defaultdict(list)
for p in P:
    tg[p['target_id']].append(p)
for t, v in sorted(tg.items()):
    if len(v) < 2:
        continue
    keys = []
    for p in sorted(v, key=lambda z: z['round']):
        s = by[p['answers'][0]['run_id']].get('target_spec') or {}
        keys.append((p['round'], tuple(s.get('region') or ()), s.get('scale'), s.get('padded')))
    identical = len({k[1:] for k in keys}) == 1
    print('  %-34s %s  %s' % (t, 'SAME SPEC (rounds differ only by TIME)' if identical
                              else 'spec differs', keys))

print()
print('=== where are the 29 "[cut]" hits, and can they fabricate agreement? ===')
n = 0
for p in P:
    for a in p['answers']:
        for m in re.finditer(r'\[cut\]', a['answer']):
            n += 1
            s = a['answer']
            lo, hi = max(0, m.start() - 34), min(len(s), m.end() + 6)
            print('  %-30s [%s] ...%s...' % (p['pair_id'], a['family'], s[lo:hi]))
print('total [cut] hits:', n)
