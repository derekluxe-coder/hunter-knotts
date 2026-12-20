# -*- coding: utf-8 -*-
"""Attack the conclusions: long-band claim, necessity-vs-presence, em-dash gap,
and the safety definition."""
import json, re, collections

d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = d['pairs']

print('=== long-band claim: "of the 20 pairs over 600 chars, 17 are DIFFERENT" ===')
for thr in (600,):
    for how in ('max', 'min', 'mean'):
        f = {'max': max, 'min': min}.get(how)
        if f:
            sel = [p for p in P if f(len(a['answer']) for a in p['answers']) > thr]
        else:
            sel = [p for p in P if sum(len(a['answer']) for a in p['answers']) / 2.0 > thr]
        print('  %s(len) > %d : n=%d  verdicts=%s' % (
            how, thr, len(sel), dict(collections.Counter(p['hand_verdict'] for p in sel))))

print()
print('=== NECESSITY vs PRESENCE: is case-fold actually decisive? ===')
same_ne = [p for p in P if p['hand_verdict'] == 'SAME'
           and len({a['answer'] for a in p['answers']}) > 1]
print('non-byte-identical SAME pairs:', len(same_ne))
n_case_alone = sum(1 for p in same_ne
                   if len({a['answer'].lower() for a in p['answers']}) == 1)
print('made EQUAL by casefold alone:', n_case_alone)
n_has_upper = sum(1 for p in same_ne
                  if any(re.search(r'[A-Z]', a['answer']) for a in p['answers']))
print('merely CONTAIN an uppercase letter (what the script counted):', n_has_upper)

print()
print('=== EM-DASH GAP in required rule 6 ===')
RULE6 = [' | ', ' / ', '; ', ' - ', ' -- ', ', ']   # verbatim from the survey
print('rule-6 separator list as written:', RULE6, '(note: no U+2014 / U+2013)')
emd = [p['pair_id'] for p in same_ne
       if any(('—' in a['answer'] or '–' in a['answer']) for a in p['answers'])]
print('non-identical SAME pairs containing an em/en dash:', len(emd), 'of', len(same_ne))
print(' ', emd)
for pid in ('rt23-line67-head#r1', 'm324-hh42-lines5-7#r1'):
    p = [x for x in P if x['pair_id'] == pid][0]
    print('  cited example %s em-dash present: %s' % (
        pid, [('—' in a['answer']) for a in p['answers']]))

print()
print('=== SAFETY DEFINITION: how many real CONFLICTS does the naive rule hide? ===')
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


diff = [p for p in P if p['hand_verdict'] == 'DIFFERENT']
hidden = [p for p in diff if naive(p) in ('ONE_SIDED', 'BOTH_UNRESOLVED', 'SAME')]
print('hand DIFFERENT pairs:', len(diff))
print('of those, naive presents as a NON-conflict:', len(hidden),
      dict(collections.Counter(naive(p) for p in hidden)))
print('  ->', [p['pair_id'] for p in hidden])
