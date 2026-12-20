import json, os

OUT = 'scratch/_s22/_adv_nb1888_v2'
d = json.load(open(os.path.join(OUT, 'stephens_enum.json'), encoding='utf-8'))
rows = d['rows']

print('=== rows tagged Mrs. William H. / Mrs W. H. / William Henry ===')
for r in rows:
    if any(p in ('Stephens, Mrs. William H.', 'Stephens, Mrs W. H.', 'Stephens, William Henry') for p in r['people']):
        print(' ', r['date'], '|', r['paper'], '|', r['title'], '|', r['people'], '|', repr(r['summary'])[:120])

print()
print('=== every Stephens-tagged article dated 1885-1899 ===')
old = []
for r in rows:
    dt = r['date']
    if not dt or len(dt) < 10:
        continue
    y = int(dt[6:10])
    if 1885 <= y <= 1899:
        old.append((y, int(dt[0:2]), int(dt[3:5]), r))
old.sort()
for y, m, day, r in old:
    print(' ', r['date'], '|', r['paper'][:26], '|', r['title'][:24], '|', ';'.join(r['people'])[:46], '|', (r['summary'] or '')[:90])
print(' n 1885-1899 =', len(old))

nodate = [r for r in rows if not r['date']]
print(' rows with null date:', len(nodate))
