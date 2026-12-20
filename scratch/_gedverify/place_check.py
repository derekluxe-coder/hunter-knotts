import json

pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
ev = json.load(open('record/events.json', encoding='utf-8'))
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
print('families rebuilt:', len(famrec))

fams = {}
for r in famrec:
    for role in ('husb', 'wife'):
        if r[role]:
            fams.setdefault(r[role], []).append(r['id'])
byfid = {r['id']: r for r in famrec}
evid = {e['event_id']: e for e in ev}


def last(n):
    return n.split(',')[0].split()[-1].lower() if n else ''


placed = unplaced = multi = 0
mismatch = []
for p in pj:
    mm = p.get('marriage')
    if not mm:
        continue
    fs = fams.get(p['id'], [])
    e = evid[mm['event_id']]
    sp = e.get('spouse_name')
    if not fs:
        unplaced += 1
        print('NO-FAM ', p['id'], p['name'][:40], '|', mm['date'], '| spouse:', sp)
        continue
    if len(fs) > 1:
        multi += 1
    cand = []
    for fid in fs:
        r = byfid[fid]
        other = r['wife'] if r['husb'] == p['id'] else r['husb']
        cand.append((fid, byid[other]['name'] if other in byid else None))
    placed += 1
    match = any(sp and o and (last(sp) in o.lower() or last(o) in sp.lower()) for _, o in cand)
    if not match:
        mismatch.append((p['id'], p['name'][:35], sp, cand))

print('placeable (person has >=1 FAMS):', placed)
print('unplaceable (no FAM at all):', unplaced)
print('persons with >1 FAMS among these:', multi)
print('spouse-name matches no FAMS partner:', len(mismatch))
for x in mismatch:
    print('  MISMATCH', x)

# distinct families that would receive a MARR, and collisions
famhits = {}
for p in pj:
    mm = p.get('marriage')
    if not mm:
        continue
    for fid in fams.get(p['id'], []):
        famhits.setdefault(fid, []).append((p['id'], mm['date']))
print('distinct FAM records that would receive at least one MARR:', len(famhits))
for fid, v in sorted(famhits.items()):
    if len({d for _, d in v}) > 1:
        print('  COLLISION', fid, v)
