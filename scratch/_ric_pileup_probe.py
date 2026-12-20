import json
from collections import defaultdict

seg = json.load(open('dna/gedmatch/segments_20260919.json'))['segments']
BIN = 10_000_000
cov = defaultdict(set)   # (chr, bin) -> set of kits
for s in seg:
    c = s[2]
    if c == 'X':
        continue
    a, b = int(s[3]), int(s[4])
    for p in range(a // BIN, b // BIN + 1):
        cov[(c, p)].add(s[0])

counts = sorted(((len(v), k) for k, v in cov.items()), reverse=True)
print('total autosomal segment rows:', len([s for s in seg if s[2] != 'X']))
print('distinct kits with any autosomal segment:', len(set(s[0] for s in seg if s[2] != 'X')))
print('10 Mb bins covered:', len(counts))
print()
print('TOP 20 densest 10 Mb bins (distinct kits overlapping):')
for n, k in counts[:20]:
    print('  chr %-2s %3d-%3d Mb : %d kits' % (k[0], k[1] * 10, k[1] * 10 + 10, n))
print()
print('RIC window bins (chr11 90-130 Mb):')
ranks = {k: i + 1 for i, (n, k) in enumerate(counts)}
for p in range(9, 13):
    k = ('11', p)
    print('  chr11 %3d-%3d Mb : %d kits  (rank %d of %d)' % (p * 10, p * 10 + 10, len(cov.get(k, ())), ranks.get(k, -1), len(counts)))
import statistics
vals = [n for n, k in counts]
print()
print('bin kit-count: median %.1f  mean %.2f  p90 %.1f  max %d' % (
    statistics.median(vals), statistics.mean(vals),
    sorted(vals)[int(0.9 * len(vals))], max(vals)))
