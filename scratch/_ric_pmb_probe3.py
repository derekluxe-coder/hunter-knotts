import json
d = json.load(open('dna/gedmatch/PEOPLE_MATCH_BOTH.json'))
res = d['results']
for anchor, v in res.items():
    rows = v['rows']
    hdr = rows[0]
    print('=== anchor', anchor, 'other_kit', v['other_kit'], 'data rows', len(rows) - 1)
    print('   header', hdr)
    for r in rows:
        flat = ' | '.join(str(c) for c in r)
        if 'A898205' in flat or 'A310366' in flat or 'RIC' in flat or 'Francis_C' in flat:
            print('   HIT:', r)
    print()
