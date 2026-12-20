import json
d = json.load(open('dna/gedmatch/GLOBAL_TREE_SURNAMES.json'))
for term in ('Knott', 'Hunter', 'Stephens', 'Cartwright', 'Kilgore'):
    rows = d[term]
    print('===', term, 'rows', len(rows))
k = d['Knott']
hits = [r for r in k if any('6214816' in str(c) for c in r)]
print()
print('Knott rows naming GEDCOM 6214816:', len(hits))
for h in hits:
    print(h)
print()
# any Ontario / 1850 Knott rows globally
ont = [r for r in k if any('ntario' in str(c) or 'Canada' in str(c) for c in r)]
print('Knott rows mentioning Ontario/Canada:', len(ont))
for r in ont:
    print(r)
