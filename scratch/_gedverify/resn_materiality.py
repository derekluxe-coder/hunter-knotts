import re, collections
L = [l.rstrip('\n') for l in open('record/hunter-knotts.ged', encoding='utf-8')]
fam = collections.defaultdict(lambda: {'HUSB': None, 'WIFE': None, 'CHIL': []})
cur = None
for l in L:
    m = re.match(r'^0 @(F\d+)@ FAM', l)
    if m:
        cur = m.group(1); continue
    if l.startswith('0 '):
        cur = None; continue
    if cur:
        t, v = l[2:].split(' ', 1); v = v.strip('@')
        if t == 'CHIL': fam[cur]['CHIL'].append(v)
        else: fam[cur][t] = v

liv = ['P0001', 'P0002', 'P0003', 'P0005']
print("Relationships AMONG the four byte-identical records:")
for f, r in fam.items():
    inv = [x for x in (r['HUSB'], r['WIFE'], *r['CHIL']) if x in liv]
    if len(inv) > 1:
        print("  %s: HUSB=%s WIFE=%s CHIL=%s  -> involves %s" % (f, r['HUSB'], r['WIFE'], r['CHIL'], inv))

print("\nMerge-pair legality (what a duplicate-merge engine sees):")
for i in range(len(liv)):
    for j in range(i + 1, len(liv)):
        a, b = liv[i], liv[j]; why = []
        for f, r in fam.items():
            if {r['HUSB'], r['WIFE']} == {a, b}: why.append("spouses in %s -> self-marriage" % f)
            if a in r['CHIL'] and b in (r['HUSB'], r['WIFE']): why.append("%s is parent of %s in %s -> self-parent" % (b, a, f))
            if b in r['CHIL'] and a in (r['HUSB'], r['WIFE']): why.append("%s is parent of %s in %s -> self-parent" % (a, b, f))
        print("  %s+%s: %s" % (a, b, ("BLOCKED: " + "; ".join(why)) if why else "no direct structural conflict"))

print("\nAre the four records actually distinguishable by an importer?")
for p in liv:
    ctx = [l for l in L if ('@%s@' % p) in l]
    print("  %s appears in: %s" % (p, ctx))

print("\nWhat identifying data does each living record CONTAIN?")
blk = {}; c = None
for l in L:
    m = re.match(r'^0 @(P\d+)@ INDI', l)
    if m: c = m.group(1); blk[c] = []; continue
    if l.startswith('0 '): c = None; continue
    if c: blk[c].append(l)
for p in liv:
    ids = [l for l in blk[p] if not re.match(r'^1 (FAMC|FAMS)', l)]
    print("  %s non-structural lines: %s" % (p, ids))
