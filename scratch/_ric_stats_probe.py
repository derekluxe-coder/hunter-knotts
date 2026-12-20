import json
from collections import defaultdict
om = json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']
# is 'gen' a deterministic function of shared_cm?
g = defaultdict(set)
for x in om:
    g[x['shared_cm']].add(round(x['gen'], 5))
multi = {k: v for k, v in g.items() if len(v) > 1}
print('distinct shared_cm values:', len(g), '| shared_cm values mapping to >1 gen value:', len(multi))
print('  => gen is a deterministic transform of shared_cm:', len(multi) == 0)
print()
tot = len(om)
band = [x for x in om if 35.0 <= x['shared_cm'] <= 45.0]
ge = [x for x in om if x['shared_cm'] >= 39.2]
print('pool size:', tot)
print('matches in 35-45 cM band:', len(band), '(%.1f%%)' % (100 * len(band) / tot))
print('matches >= 39.2 cM      :', len(ge), '(%.1f%%)  => *RIC ranks #%d of %d by total cM' % (100 * len(ge) / tot, len(ge), tot))
print()
# single-segment-ness
seg = json.load(open('dna/gedmatch/segments_20260919.json'))['segments']
bykit = defaultdict(list)
for s in seg:
    bykit[s[0]].append(s)
onechr = sum(1 for k, v in bykit.items() if len(set(s[2] for s in v)) == 1)
print('kits with a segment record:', len(bykit), '| of those, all segments on ONE chromosome:', onechr,
      '(%.1f%%)' % (100 * onechr / len(bykit)))
print()
# largest/total ratio
print('*RIC largest/total = 28.1/39.2 = %.3f' % (28.1 / 39.2))
ratios = [x['largest'] / x['shared_cm'] for x in om if x['shared_cm'] > 0]
ratios.sort()
import statistics
print('pool median largest/total ratio: %.3f' % statistics.median(ratios))
hi = sum(1 for r in ratios if r >= 28.1 / 39.2)
print('matches with ratio >= *RIC\'s: %d of %d (%.1f%%)' % (hi, len(ratios), 100 * hi / len(ratios)))
