# -*- coding: utf-8 -*-
import json, collections
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = d['pairs']
print('--- interpretation: ANSWER STRINGS over 600 chars ---')
for thr in (600, 500, 400, 300):
    strs = [(p, a) for p in P for a in p['answers'] if len(a['answer']) > thr]
    print('strings len > %d : n=%d  verdict of owning pair=%s' % (
        thr, len(strs), dict(collections.Counter(p['hand_verdict'] for p, a in strs))))
    print('   distinct pairs:', len({p['pair_id'] for p, a in strs}),
          dict(collections.Counter(p['hand_verdict'] for p in
                                   {p['pair_id']: p for p, a in strs}.values())))
print()
print('--- combined length (both answers) over 600 ---')
for thr in (600,):
    sel = [p for p in P if sum(len(a['answer']) for a in p['answers']) > thr]
    print('sum > %d : n=%d %s' % (thr, len(sel),
          dict(collections.Counter(p['hand_verdict'] for p in sel))))
print()
print('--- search for ANY pair-level threshold giving n=20 ---')
for thr in range(100, 900, 10):
    for how, f in (('max', max), ('min', min)):
        sel = [p for p in P if f(len(a['answer']) for a in p['answers']) > thr]
        if len(sel) == 20:
            print('  %s(len)>%d gives n=20, verdicts=%s' % (
                how, thr, dict(collections.Counter(p['hand_verdict'] for p in sel))))
print()
print('--- the 6 cited "sole conflict is one word" token pairs: do they occur? ---')
CITED = [('left', 'Clk'), ('for bill', 'fee bill'),
         ('the administrators', 'the administrator'),
         ('purpoze', 'purpose'), ('paid', 'said'),
         ('W. S. Scott', 'Wm. S. Scott')]
allstr = [a['answer'] for p in P for a in p['answers']]
for x, y in CITED:
    print('  %-22s in-corpus=%-5s | %-22s in-corpus=%s' % (
        repr(x), any(x in s for s in allstr), repr(y), any(y in s for s in allstr)))
