# -*- coding: utf-8 -*-
"""Join the pair skeleton with the hand verdicts -> scratch/_s19/groundtruth.json"""
import json, collections, importlib.util, re, sys

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

bp = load('scratch/_s19/_build_pairs.py', 'bp')
vd = load('scratch/_s19/_verdicts.py', 'vd')

entries = bp.build()
ids = {e['pair_id'] for e in entries}
missing = ids - set(vd.V)
extra = set(vd.V) - ids
assert not missing, 'unjudged pairs: %s' % sorted(missing)
assert not extra, 'verdicts for unknown pairs: %s' % sorted(extra)
assert set(vd.IMPOSSIBLE) <= ids, sorted(set(vd.IMPOSSIBLE) - ids)

FIELDY = re.compile(r'(\|| / |; |, | - | — )')
for e in entries:
    v, why = vd.V[e['pair_id']]
    e['hand_verdict'] = v
    e['hand_reason'] = why
    e['impossible_without_declared_fields'] = e['pair_id'] in vd.IMPOSSIBLE
    if e['pair_id'] in vd.IMPOSSIBLE:
        e['impossible_reason'] = vd.IMPOSSIBLE[e['pair_id']]
    e['marginal'] = why.startswith('marginal')
    e['question_declares_fields'] = False   # measured: no answer carries a field schema
    e['multi_field'] = any(bool(FIELDY.search(a['answer'] or '')) for a in e['answers'])

out = {
    'built': 'scratch/_s19/_emit_groundtruth.py',
    'source': 'scratch/vision_test/engine/runs.json (read-only)',
    'source_sha_note': 'see report for measured commands',
    'unit': 'one cross-family ROUND pair: same target_id, same target_spec '
            'region+scale, run timestamps within 300 s',
    'families': {'cowork-opus': 'opus', 'claude-opus': 'opus', 'cowork-fable': 'fable'},
    'excluded_reader': 'claude-sonnet (156 OK runs) - no family declared for it in the task',
    'classes': ['SAME', 'DIFFERENT', 'ONE_SIDED', 'BOTH_UNRESOLVED'],
    'rule_applied': vd.__doc__,
    'counts': dict(collections.Counter(e['hand_verdict'] for e in entries)),
    'pairs': entries,
}
with open('scratch/_s19/groundtruth.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)

print('wrote scratch/_s19/groundtruth.json')
print('pairs', len(entries), 'targets', len({e['target_id'] for e in entries}))
print('counts', out['counts'])
print('marginal', sum(e['marginal'] for e in entries))
print('impossible_without_declared_fields', sum(e['impossible_without_declared_fields'] for e in entries))
print('multi_field pairs', sum(e['multi_field'] for e in entries))

# how far naive normalisation gets you on the SAME verdicts
same = [e for e in entries if e['hand_verdict'] == 'SAME']
def squash(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())
exact = sum(1 for e in same if len({a['answer'] for a in e['answers']}) == 1)
sq = sum(1 for e in same if len({squash(a['answer']) for a in e['answers']}) == 1)
print('SAME reachable by byte equality: %d/%d' % (exact, len(same)))
print('SAME reachable by casefold+strip-nonalnum: %d/%d' % (sq, len(same)))
print('SAME needing real normalisation: %d/%d' % (len(same) - sq, len(same)))
