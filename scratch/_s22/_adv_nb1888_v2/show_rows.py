import json

d = json.load(open('scratch/_s22/_adv_nb1888_v2/stephens_enum.json', encoding='utf-8'))
rows = d['rows']
tags = d['stephens_person_tags']

print('TOTAL distinct Stephens-surname person tags:', len(tags))
print('TOTAL articles carrying a Stephens person tag:', len(rows))


def dump(match, label):
    print('\n==== ' + label + ' ====')
    sel = [r for r in rows if any(p == match for p in r['people'])]
    sel.sort(key=lambda r: (r['date'][6:10], r['date'][0:2], r['date'][3:5]))
    for r in sel:
        print('  %s | %-26s | %-28s | %s' % (r['date'], r['paper'][:26], r['title'][:28], (r['summary'] or '')[:150]))
    print('  n =', len(sel))


dump('Stephens, Harry', 'Stephens, Harry  (tag 852089)')
dump('Stephens, William H.', 'Stephens, William H.  (tag 852636)')
dump('Stephens Jr, William H.', 'Stephens Jr, William H.  (tag 852637)')
dump('Stephens, Mrs W. H.', 'Stephens, Mrs W. H.')

# any tag containing Harry
print('\n==== every tag containing "Harry" ====')
for n, c in tags:
    if 'Harry' in n or 'Harr' in n:
        print('  %4d  %s' % (c, n))

print('\n==== every tag containing "W. H." or "Wm" or "William" ====')
for n, c in tags:
    if 'W. H.' in n or 'Wm' in n or 'William' in n or 'W.H.' in n:
        print('  %4d  %s' % (c, n))

# pre-1900 rows overall
print('\n==== ALL Stephens-tagged articles dated before 1900 ====')
old = [r for r in rows if int(r['date'][6:10]) < 1900]
old.sort(key=lambda r: (r['date'][6:10], r['date'][0:2], r['date'][3:5]))
for r in old:
    print('  %s | %-24s | %-26s | %s | %s' % (r['date'], r['paper'][:24], r['title'][:26], ';'.join(r['people'])[:40], (r['summary'] or '')[:110]))
print('  n pre-1900 =', len(old))
