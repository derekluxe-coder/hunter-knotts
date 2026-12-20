import io
want = ['M167', 'SRY2627', 'P312', 'S116', 'DF27', 'S250', 'Z198', 'Z195', 'Z209',
        'U106', 'S21', 'M269', 'L21', 'M529', 'U152', 'S28', 'L51', 'L11', 'P311']
vs = {}
for ln in io.open('dna/23andme/yhaplo_isogg_variants.txt', encoding='utf-8', errors='replace'):
    p = [c.strip() for c in ln.rstrip('\n').split('\t')]
    if p and p[0] in want:
        vs.setdefault(p[0], p)
print('ISOGG rows (name, haplogroup, alias, rsid, pos, change):')
for w in want:
    print('  ', w, '->', vs.get(w))

positions = {}
for w, p in vs.items():
    try:
        positions[int(p[4])] = positions.get(int(p[4]), []) + [w]
    except Exception:
        pass
print()
print('typed calls in the raw file at those Y positions:')
found = {}
for ln in io.open('dna/23andme/genome_Derek_Hunter_v4_Full_20250214212024.txt', encoding='utf-8', errors='replace'):
    if ln.startswith('#'):
        continue
    p = ln.rstrip('\n').split('\t')
    if len(p) < 4 or p[1] != 'Y':
        continue
    try:
        pos = int(p[2])
    except Exception:
        continue
    if pos in positions:
        found.setdefault(pos, []).append((p[0], p[3]))
for pos in sorted(positions):
    print('  pos %-9d %-18s -> %s' % (pos, '/'.join(positions[pos]), found.get(pos, 'NOT TYPED ON THIS CHIP')))
