# -*- coding: utf-8 -*-
import json, re, collections
runs = json.load(open('scratch/vision_test/engine/runs.json', encoding='utf-8'))
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = d['pairs']

print('=== claim: target_spec holds only image/region/scale; 0 answers carry a schema ===')
ks = collections.Counter()
for r in runs:
    s = r.get('target_spec')
    if isinstance(s, dict):
        ks.update(s.keys())
print('target_spec key histogram across all 497 runs:', dict(ks))
print('pairs whose target_spec is None:', sum(1 for p in P if not p['target_spec']))

print()
print('=== claim: claude-opus never co-occurs with a fable run on any target ===')
ok = [r for r in runs if r.get('status') == 'OK']
byt = collections.defaultdict(set)
for r in ok:
    byt[r['target_id']].add(r['reader'])
co = [t for t, s in byt.items() if 'claude-opus' in s and 'cowork-fable' in s]
print('targets with BOTH claude-opus and cowork-fable OK runs:', len(co), co)

print()
print('=== claim: if sonnet were a family, +2 targets (m332-..., m333-...) ===')
FAM2 = {'cowork-opus': 'opus', 'claude-opus': 'opus',
        'cowork-fable': 'fable', 'claude-sonnet': 'sonnet'}
byt2 = collections.defaultdict(set)
for r in ok:
    byt2[r['target_id']].add(FAM2[r['reader']])
old = {t for t, s in byt2.items() if {'opus', 'fable'} <= s}
new = {t for t, s in byt2.items() if len(s) >= 2}
print('multi-family targets, opus-vs-fable only:', len(old))
print('multi-family targets if sonnet counts:', len(new))
extra = sorted(new - old)
print('extra targets (%d):' % len(extra), extra)
for t in extra:
    print('   ', t, sorted(byt2[t]), sorted({r['reader'] for r in ok if r['target_id'] == t}))

print()
print('=== HAZARD: rule 5 "[letters] = that letter" applied to [cut]/[blank]/[illegible] ===')
tok = re.compile(r'\[(cut|blank|illegible|unresolved|total|boxed|margin)\]')
both_cut = []
one_cut = []
for p in P:
    hits = [bool(tok.search(a['answer'])) for a in p['answers']]
    if all(hits):
        both_cut.append((p['pair_id'], p['hand_verdict']))
    elif any(hits):
        one_cut.append((p['pair_id'], p['hand_verdict']))
print('pairs where BOTH sides carry a [cut]/[blank]-class token:', len(both_cut))
for x in both_cut:
    print('   ', x)
print('pairs where ONE side does:', len(one_cut))
for x in one_cut:
    print('   ', x)
