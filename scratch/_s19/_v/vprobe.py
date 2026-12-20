# -*- coding: utf-8 -*-
"""Adversarial probe: do the CITED regexes actually measure the CLAIMED thing?"""
import json, re, collections

d = json.load(open('scratch/_s19/groundtruth.json', encoding='utf-8'))
S = {'opus': [], 'fable': []}
for p in d['pairs']:
    for a in p['answers']:
        S[a['family']].append(a['answer'])
ALL = S['opus'] + S['fable']

print('=== 1. "[abc] asserted-but-uncertain letters" regex \\[[A-Za-z0-9.,]{1,12}\\] ===')
pat = r'\[[A-Za-z0-9.,À-ɏ]{1,12}\]'
hits = collections.Counter(m for s in ALL for m in re.findall(pat, s))
print('total hits', sum(hits.values()), ' distinct', len(hits))
oneortwo = sum(v for k, v in hits.items() if re.fullmatch(r'\[[A-Za-z]{1,2}\]', k))
print('hits that are actually 1-2 LETTER assertions:', oneortwo)
print('most common matches:', hits.most_common(25))

print()
print('=== 2. "ascii fraction 65 1/2" regex \\b\\d/\\d\\b ===')
hits2 = collections.Counter(m for s in ALL for m in re.findall(r'\b\d/\d\b', s))
print('total hits', sum(hits2.values()), hits2.most_common())
print('-- context of each hit --')
for f in ('opus', 'fable'):
    for s in S[f]:
        for m in re.finditer(r'\b\d/\d\b', s):
            a, b = max(0, m.start() - 22), min(len(s), m.end() + 12)
            print('  [%s] ...%s...' % (f, s[a:b].replace('\n', ' ')))

print()
print('=== 3. "Do/do ditto" -- is lowercase "do" ever ordinary English? ===')
for f in ('opus', 'fable'):
    for s in S[f]:
        for m in re.finditer(r'\bdo\b', s):
            a, b = max(0, m.start() - 40), min(len(s), m.end() + 40)
            print('  [%s] ...%s...' % (f, s[a:b]))
print('capital-Do strings: opus %d fable %d' % (
    sum(1 for s in S['opus'] if re.search(r'\bDo\b', s)),
    sum(1 for s in S['fable'] if re.search(r'\bDo\b', s))))
print('lower-do strings:   opus %d fable %d' % (
    sum(1 for s in S['opus'] if re.search(r'\bdo\b', s)),
    sum(1 for s in S['fable'] if re.search(r'\bdo\b', s))))
