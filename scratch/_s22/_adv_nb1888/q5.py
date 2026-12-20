import json, io, re

OUT = 'scratch/_s22/_adv_nb1888/'
allres = {r['id']: r for r in json.load(io.open(OUT + 'all_stephens_full.json', encoding='utf-8'))}

want = [971269, 1355673, 1519722, 1374595, 1370787, 957268, 1370734, 1338431]
for i in want:
    r = allres.get(i)
    if not r:
        print('!! %s not in pull' % i)
        continue
    print('=' * 74)
    print('ID %s | name=%r | date=%s' % (i, r.get('name'), r.get('date')))
    print('ancestors:', r.get('ancestors'), '| assets:', len(r.get('assets') or []))
    md = r.get('metadata', {}) or {}
    for grp in ['publisher', 'title', 'date', 'people_mentioned', 'notes', 'description', 'unique_id']:
        for e in md.get(grp, []) or []:
            v = e.get('value')
            if isinstance(v, dict):
                v = v.get('name')
            elif isinstance(v, list):
                v = [x.get('name') if isinstance(x, dict) else x for x in v]
            print('   %-18s : %r' % (e.get('fieldName'), v))
    print()

print('=' * 74)
print('SUNDAY CHECK: distinct dates present in Jan 1888 pull')
import glob
jan = {}
for f in glob.glob(OUT + 'jan1888_p*.json'):
    d = json.load(io.open(f, encoding='utf-8'))
    for r in d.get('results', []):
        jan[r['id']] = r
import datetime
ds = sorted({r.get('date') for r in jan.values()})
for d in ds:
    m, dd, y = d.split('/')
    print('   %s  %s' % (d, datetime.date(int(y), int(m), int(dd)).strftime('%A')))
missing = []
for dd in range(1, 32):
    s = '01/%02d/1888' % dd
    if s not in ds:
        missing.append((s, datetime.date(1888, 1, dd).strftime('%A')))
print('   -- dates with NO index entry:')
for s, w in missing:
    print('      %s %s' % (s, w))
