import json
import re

# Derek's chart Moore people
persons = json.load(open('record/persons.json'))
chart = [p for p in persons if 'moore' in (p.get('name') or '').lower()]
print('chart Moore persons:', len(chart))
for p in chart:
    print('   ahn', p.get('ahn'), '|', p.get('name'), '|', p.get('birth') or p.get('birth_date') or '', '|', p.get('confidence'))

t = json.load(open('dna/gedmatch/RIC_TREE_MORE_SURNAMES.json'))
print()
print('RIC_TREE_MORE_SURNAMES keys:', list(t.keys()))
for k in t:
    v = t[k]
    print('  ', k, '->', len(v) if hasattr(v, '__len__') else v)

mo = t.get('Moore') or []
print()
print('--- Moore rows in RIC tree capture ---')
for r in mo:
    print('   ', r if isinstance(r, str) else json.dumps(r)[:200])

big = json.load(open('dna/gedmatch/TREE_6214816_20260920.json'))
people = big.get('individuals') or big.get('people') or []
if isinstance(people, list):
    moores = [p for p in people if 'moore' in json.dumps(p).lower()]
    print()
    print('Moore-bearing records in the 208-person sweep:', len(moores))
    yrs = []
    for p in moores[:200]:
        s = json.dumps(p)
        for y in re.findall(r'\b1[6-9]\d\d\b', s):
            yrs.append(int(y))
    if yrs:
        print('  year range in Moore records:', min(yrs), '-', max(yrs))
    for p in moores[:12]:
        print('   ', json.dumps(p)[:190])
