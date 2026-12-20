import json, sys, os
from collections import Counter

def ahnset(path):
    d = json.load(open(path, encoding='utf-8'))
    ahns = set(); tot = 0; multi = 0
    for p in d:
        a = p.get('ahn')
        if not a:
            continue
        tot += 1
        if isinstance(a, list):
            if len(a) != 1:
                multi += 1
            for x in a:
                ahns.add(int(x))
        else:
            ahns.add(int(a))
    return d, ahns, tot, multi

def empties(ahns):
    out = []
    for A in sorted(ahns):
        for s in (2 * A, 2 * A + 1):
            if s not in ahns:
                out.append(s)
    return out

for path in ['record/persons.json', 'record/persons_joined.json', 'out/persons_joined.json']:
    if not os.path.exists(path):
        print(path, 'MISSING'); continue
    d, ahns, tot, multi = ahnset(path)
    e = empties(ahns)
    print('=== %s' % path)
    print('  entries=%d  with-ahn=%d  multi-ahn-entries=%d  distinct-ahn-ints=%d' % (len(d), tot, multi, len(ahns)))
    print('  empty parent slots = %d' % len(e))
    print('  first 16: %s' % e[:16])
    print('  by gen: %s' % dict(sorted(Counter(s.bit_length() for s in e).items())))
