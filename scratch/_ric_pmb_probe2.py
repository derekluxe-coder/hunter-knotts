import json
d = json.load(open('dna/gedmatch/PEOPLE_MATCH_BOTH.json'))
print('tool', d['tool'], 'captured', d['captured_utc'])
res = d['results']
for anchor, v in res.items():
    print('=== anchor kit', anchor, type(v), len(v) if hasattr(v, '__len__') else '')
    if isinstance(v, dict):
        print('   keys', list(v.keys()))
        rows = v.get('rows') or v.get('data') or []
    else:
        rows = v
    print('   rows', len(rows))
    if rows:
        print('   sample', json.dumps(rows[0])[:400])
    flat = json.dumps(rows)
    print('   contains A898205:', 'A898205' in flat)
    print('   contains A310366:', 'A310366' in flat)
    print('   contains A846265:', 'A846265' in flat)
