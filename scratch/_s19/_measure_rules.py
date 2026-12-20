# -*- coding: utf-8 -*-
"""For each normalisation rule, how many of the 38 hand-SAME pairs need it?
'Needs it' = the phenomenon is present on at least one side of that pair and
the two raw strings are not already equal."""
import json, re, collections

d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
same = [p for p in d['pairs'] if p['hand_verdict'] == 'SAME']
same_ne = [p for p in same if len({a['answer'] for a in p['answers']}) > 1]
print('SAME pairs: %d  (of which not byte-identical: %d)' % (len(same), len(same_ne)))

CAND = [('pipe', r' \| '), ('slash', r' / '), ('semicolon', r' ?; '),
        ('emdash', r' [—–] '), ('dash', r' - '), ('comma', r', ')]


def primary(s):
    best, n = 'none', 0
    for k, pat in CAND:
        c = len(re.findall(pat, s))
        if c > n:
            best, n = k, c
    return best


def both(p):
    return [a['answer'] for a in p['answers']]


RULES = collections.OrderedDict()
RULES['case-fold'] = lambda ss: len({s for s in ss}) > 1 and len({s.lower() for s in ss}) == 1 or any(
    re.search(r'[A-Z]', s) for s in ss)
RULES['strip markdown bold **'] = lambda ss: any('**' in s for s in ss)
RULES['delimiter-agnostic tokenising (sides differ)'] = lambda ss: len({primary(s) for s in ss}) > 1
RULES['strip/compare bracket markup [..]'] = lambda ss: any('[' in s for s in ss)
RULES['expand bracket alt sets [a/b] [a|b] + containment'] = lambda ss: any(
    re.search(r'\[[^\]]+[/|][^\]]+\]', s) for s in ss)
RULES['drop bracketed prose NOTES (>12 chars inside [])'] = lambda ss: any(
    re.search(r'\[[^\]]{13,}\]', s) for s in ss)
RULES['drop parenthetical caveats (..)'] = lambda ss: any(re.search(r'\([^)]{4,}\)', s) for s in ss)
RULES['caveat overrides head string'] = lambda ss: any(
    re.search(r'(unresolved|possibly|alt|best fit|uncertain|visibly)', s, re.I) for s in ss)
RULES['ditto / blank vocabulary -> one token'] = lambda ss: any(
    re.search(r'(ditto|\bDo\b|blank|no value|no occupation|„|")', s) for s in ss)
RULES['date value semantics (day of / 19 37)'] = lambda ss: any(
    re.search(r'(day of|\b19 \d\d\b|\b1[6-9]\d\d\b)', s) for s in ss)
RULES['decimal comma == decimal point'] = lambda ss: any(re.search(r'\d[.,]\d\d\b', s) for s in ss)
RULES['fraction 1/2 == vulgar half'] = lambda ss: any(re.search(r'[½¾¼]|\b\d/\d\b', s) for s in ss)
RULES['long-s == s'] = lambda ss: any('ſ' in s for s in ss)
RULES['caret/superscript ^d == d'] = lambda ss: any('^' in s for s in ss)
RULES['field-ORDER-insensitive (label-keyed) match'] = lambda ss: all(
    re.search(r'\b[A-Z][a-z]+ ?:? ', s) for s in ss) and len({primary(s) for s in ss}) == 1 and any(
    re.search(r'(County of|Township of|Registered No)', s) for s in ss)
RULES['tolerate one side reporting EXTRA material'] = lambda ss: abs(
    len(ss[0]) - len(ss[1])) > 0.35 * max(len(ss[0]), len(ss[1]))

for name, fn in RULES.items():
    n = sum(1 for p in same_ne if fn(both(p)))
    print('%-52s %2d / %d' % (name, n, len(same_ne)))
