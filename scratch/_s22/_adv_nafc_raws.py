import json, glob

want = {1355673: 'TARGET 1905 Mrs. William H.',
        1374595: '1888-01-16 Mrs W. H. (Felinda death window)',
        1355668: '1905-01-20 Emma E. (adjacent, same page/col)',
        971269:  '1878-01-09 marriage Barnet/Barnett Emma C.',
        1519722: '1910-10-11 Obituaries William H.'}

found = {}
for f in sorted(glob.glob('scratch/_s22/_adv_nafc_all_pg*.json')):
    d = json.loads(open(f, encoding='utf-8', errors='replace').read())
    for r in d['results']:
        if r.get('id') in want:
            found[r['id']] = (f, r)

for k, label in want.items():
    if k not in found:
        print('=== %s (id %s): NOT FOUND ===' % (label, k))
        continue
    f, r = found[k]
    print('=== %s (id %s) from %s ===' % (label, k, f))
    print(json.dumps(r, indent=1, ensure_ascii=False))
    print()
