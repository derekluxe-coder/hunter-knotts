import json
m = json.load(open('record/idmap.json', encoding='utf-8'))
ba = m['by_ahn']; bl = m['by_label']
rev = {}
for a, i in ba.items():
    rev.setdefault(i, []).append('ahn ' + a)
for a, i in bl.items():
    rev.setdefault(i, []).append('label ' + repr(a))
for n in range(190, 200):
    k = 'P%04d' % n
    print(k, rev.get(k, 'UNUSED'))
print()
P = json.load(open('record/persons.json', encoding='utf-8'))
byahn = {}
for p in P:
    for a in (p.get('ahn') or []):
        byahn[a] = p
for a in (56, 98, 99, 165, 330, 331):
    p = byahn.get(a)
    print('ahn', a, '->', ba.get(str(a)), repr(p['name']) if p else 'NO PERSON ROW', 'persons.id=', p.get('id') if p else None)
print()
# how many persons.json rows carry a P-style id vs I-style
styles = {}
for p in P:
    i = p.get('id') or ''
    styles[i[:1]] = styles.get(i[:1], 0) + 1
print('id first-char histogram in persons.json:', styles)
pstyle = [(p['id'], p.get('ahn'), p['name']) for p in P if (p.get('id') or '').startswith('P')]
print('persons.json rows with a P-style id:', len(pstyle))
for r in pstyle:
    print('   ', r)
