import json
cl = json.load(open('dna/gedmatch/TRIANGULATION_CLUSTERS.json'))
inpiles = [i for i, c in enumerate(cl) if any(m['kit'] == 'A898205' for m in c['members'])]
print('clusters containing A898205:', inpiles, [(cl[i]['chr'], int(cl[i]['start']), int(cl[i]['end'])) for i in inpiles])
print()
c = [x for x in cl if x['chr'] == '11'][0]
anchor = (21032271, 61548559)          # A846265 / JE5869973, the X-certified man
ric = (93374276, 126360403)            # RIC's full chr-11 footprint
ov_anchor, ov_ric, ov_both, ov_neither = set(), set(), set(), set()
for m in c['members']:
    a, b = int(m['start']), int(m['end'])
    oa = min(b, anchor[1]) - max(a, anchor[0])
    orr = min(b, ric[1]) - max(a, ric[0])
    ka = oa > 0
    kr = orr > 0
    if ka and kr:
        ov_both.add(m['kit'])
    elif ka:
        ov_anchor.add(m['kit'])
    elif kr:
        ov_ric.add(m['kit'])
    else:
        ov_neither.add(m['kit'])
print('chr-11 pile, 60 distinct kits, partitioned by which sub-region they actually touch:')
print('  overlap the X-certified man only :', len(ov_anchor))
print('  overlap RIC only                 :', len(ov_ric))
print('  overlap BOTH                     :', len(ov_both), sorted(ov_both))
print('  overlap NEITHER                  :', len(ov_neither))
print()
print('gap between the two RIC segments (bp):', 107670228 - 107640811)
print('RIC chr-11 footprint span (Mb):', round((126360403 - 93374276) / 1e6, 2))
print('X-certified man chr-11 segment span (Mb):', round((61548559 - 21032271) / 1e6, 2))
print('bp gap between the two (Mb):', round((93374276 - 61548559) / 1e6, 2))
