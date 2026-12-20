# -*- coding: utf-8 -*-
"""Rule 6 vs rule 11: ' | ' is BOTH a column separator and a decimal point.
Rule 4 vs rule 11: '[1/7]' is BOTH an alternative set and a 'fraction'.
Do both readings occur in the SAME string?"""
import json, re
d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
P = d['pairs']

print('=== rule 6 (\' | \' = separator) vs rule 11 (\'615 | 68\' = 615.68) ===')
for p in P:
    for a in p['answers']:
        s = a['answer']
        if ' | ' not in s:
            continue
        money = re.findall(r'\$\s?\d+ \| \d\d', s)
        cols = re.findall(r'\| \d+ \| \d+ \| \d+', s)
        if money and cols:
            print('  %s [%s]' % (p['pair_id'], a['family']))
            print('     as DECIMAL  :', money)
            print('     as COLUMNS  :', cols[:3])

print()
print('=== rule 4 ([a/b] set) vs rule 11 (\\d/\\d = fraction) ===')
for p in P:
    for a in p['answers']:
        for m in re.finditer(r'\[\d/\d\]|\d\[\d/\d\]\d', a['answer']):
            print('  %-24s [%s] %r  <- rule 11 would rewrite this to a fraction'
                  % (p['pair_id'], a['family'], m.group(0)))

print()
print('=== rule 6 collapsing repeated separators deletes EMPTY ledger columns ===')
for p in P:
    for a in p['answers']:
        for m in re.finditer(r'\|\s*\|', a['answer']):
            s = a['answer']
            lo, hi = max(0, m.start() - 40), min(len(s), m.end() + 14)
            print('  %-24s [%s] ...%s...' % (p['pair_id'], a['family'], s[lo:hi]))

print()
print('=== rule 5 ([letters] = that letter) applied to refusal markers ===')
bad = {}
for p in P:
    for a in p['answers']:
        for m in re.findall(r'[A-Z][A-Za-z.]*\[cut\]', a['answer']):
            bad[m] = bad.get(m, 0) + 1
print('name-shaped tokens ending in [cut] (rule 5 would decode X[cut] -> "Xcut"):')
print(' ', len(bad), 'distinct;', sorted(bad)[:40])
