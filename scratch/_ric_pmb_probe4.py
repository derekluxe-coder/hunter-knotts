import json
d = json.load(open('dna/gedmatch/PEOPLE_MATCH_BOTH.json'))
om = {x['kit_num']: x for x in json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']}
res = d['results']
for anchor, v in res.items():
    rows = v['rows'][1:]
    print('=== anchor', anchor, v['other_kit'], 'rows', len(rows))
    same = 0
    diff = 0
    c3_eq_total = 0
    c4_eq_largest = 0
    n = 0
    for r in rows:
        kit = r[0]
        try:
            c3 = float(r[3]); c4 = float(r[4])
        except Exception:
            continue
        n += 1
        if abs(c3 - c4) < 1e-9:
            same += 1
        else:
            diff += 1
        x = om.get(kit)
        if x:
            if abs(c3 - float(x['shared_cm'])) < 1e-9:
                c3_eq_total += 1
            if abs(c4 - float(x['largest'])) < 1e-9:
                c4_eq_largest += 1
    print('   numeric rows', n, '| col3 == col4:', same, '| differ:', diff)
    print('   col3 == one-to-many shared_cm (total with Derek):', c3_eq_total)
    print('   col4 == one-to-many largest segment with Derek:', c4_eq_largest)
    print('   sample 5:', [r[:5] for r in rows[:5]])
    print()
# compare the two anchor lists' membership
a = {r[0] for r in res['MOTHERSIDE_ANCHOR']['rows'][1:]}
b = {r[0] for r in res['FATHERSIDE_CANDIDATE_HunterCantrell']['rows'][1:]}
print('mother-anchor set', len(a), 'father-anchor set', len(b), 'intersection', len(a & b))
print('identical sets:', a == b)
