import json
import re

persons = json.load(open('record/persons.json'))
chart = set()
for p in persons:
    nm = (p.get('name') or '')
    for tok in re.findall(r"[A-Za-z']{3,}", nm):
        chart.add(tok.upper())

big = json.load(open('dna/gedmatch/TREE_6214816_20260920.json'))
people = big.get('individuals') or big.get('people') or []
tree_sur = {}
for p in people:
    nm = p.get('name') or ''
    if not nm or 'HIDDEN' in nm:
        continue
    toks = re.findall(r"[A-Za-z']{3,}", nm)
    if toks:
        tree_sur[toks[-1].upper()] = tree_sur.get(toks[-1].upper(), 0) + 1

hits = sorted([(v, k) for k, v in tree_sur.items() if k in chart], reverse=True)
print('named individuals in RIC GEDCOM sweep:', len([p for p in people if p.get('name') and 'HIDDEN' not in p['name']]))
print('distinct surnames in that sweep:', len(tree_sur))
print()
print('SURNAMES PRESENT IN BOTH *RIC GEDCOM SWEEP AND DEREK CHART:')
for v, k in hits:
    print('   ', k, '-> ', v, 'people in RIC tree')
print()
print('top RIC-tree surnames overall:')
for v, k in sorted([(v, k) for k, v in tree_sur.items()], reverse=True)[:15]:
    print('   ', k, v)

# ahn 42 / 21 detail
for p in persons:
    if p.get('ahn') in ([21], [42], 21, 42):
        print()
        print(json.dumps(p)[:900])
