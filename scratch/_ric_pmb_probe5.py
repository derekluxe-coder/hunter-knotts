import json
d = json.load(open('dna/gedmatch/PEOPLE_MATCH_BOTH.json'))
om = {x['kit_num']: x for x in json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']}
res = d['results']
for anchor, v in res.items():
    rows = [r for r in v['rows'][1:] if r[0] not in ('✓',)]
    vals = []
    for r in rows:
        try:
            vals.append((float(r[3]), r[0], r[2]))
        except Exception:
            pass
    vals.sort(reverse=True)
    print('=== ', anchor, v['other_kit'], 'numeric rows', len(vals))
    print('   max', vals[0], ' min', vals[-1])
    for i, t in enumerate(vals):
        if t[1] == 'A898205':
            print('   *RIC rank', i + 1, 'of', len(vals), t)
    print()
for k in ('A846265', 'A281847'):
    x = om.get(k)
    print(k, '->', None if x is None else {kk: x[kk] for kk in ('name', 'shared_cm', 'largest', 'x_shared_cm', 'Y_haplo', 'MT_haplo', 'id_family', 'gen')})
