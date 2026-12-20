import json, re

pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
byid = {p['id']: p for p in pj}
famkey, famrec = {}, []
for p in pj:
    f, m = p.get('father_id'), p.get('mother_id')
    if not (f or m):
        continue
    k = (f, m)
    if k not in famkey:
        famkey[k] = 'F%04d' % (len(famrec) + 1)
        famrec.append({'id': famkey[k], 'husb': f, 'wife': m, 'chil': []})
    famrec[[r['id'] for r in famrec].index(famkey[k])]['chil'].append(p['id'])
fams = {}
for r in famrec:
    for role in ('husb', 'wife'):
        if r[role]:
            fams.setdefault(r[role], []).append(r['id'])

hits = {}
for p in pj:
    mm = p.get('marriage')
    if not mm:
        continue
    for fid in fams.get(p['id'], []):
        hits.setdefault(fid, []).append((p['id'], mm['date'], mm['event_id']))
print('FAM records receiving >=1 person marriage fact:', len(hits))
pairs = {k: v for k, v in hits.items() if len(v) > 1}
print('FAM records receiving 2 person facts (pair collapse):', len(pairs))
for k, v in sorted(pairs.items()):
    print('  ', k, v)

# asymmetry inside one INDI: does a person with a marriage fact get BIRT/DEAT in the ged?
g = open('record/hunter-knotts.ged', encoding='utf-8').read().splitlines()
blocks, cur = {}, None
for ln in g:
    m = re.match(r'^0 @(P\d{4})@ INDI$', ln)
    if m:
        cur = m.group(1); blocks[cur] = []
    elif ln.startswith('0 '):
        cur = None
    elif cur:
        blocks[cur].append(ln)
n_with = sum(1 for p in pj if p.get('marriage'))
have_other = sum(1 for p in pj if p.get('marriage') and any(l.startswith(('1 BIRT', '1 DEAT', '1 BURI')) for l in blocks.get(p['id'], [])))
print('persons with a marriage fact:', n_with, '| of those, INDI block carries BIRT/DEAT/BURI:', have_other)
print('any 1 MARR line in ged:', sum(1 for l in g if l.startswith('1 MARR')))
for fid in ('F0024', 'F0038', 'F0063'):
    i = g.index('0 @%s@ FAM' % fid)
    j = i + 1
    while j < len(g) and not g[j].startswith('0 '):
        j += 1
    print('--- shipped', fid, 'lines', i + 1, '-', j)
    for k in range(i, j):
        print('   %d: %s' % (k + 1, g[k]))
