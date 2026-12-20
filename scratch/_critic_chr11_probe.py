import json
d = json.load(open('dna/gedmatch/segments_20260919.json'))
segs = d['segments']
RIC_S, RIC_E = 93374276, 126360403


def rows(kit):
    return [r for r in segs if r[0] == kit]


for label, kit in [("father-side candidate A281847", 'A281847'),
                   ("mother-side anchor A846265", 'A846265'),
                   ("mother-side dup JE5869973", 'JE5869973')]:
    rs = rows(kit)
    print("===", label, "->", len(rs), "segments")
    for r in rs:
        print("   chr", r[2], r[3], "-", r[4], r[5], "cM", r[7])

ov = []
for r in segs:
    if r[2] != '11':
        continue
    if r[0] in ('A898205', 'A310366'):
        continue
    s, e = int(r[3]), int(r[4])
    o = min(e, RIC_E) - max(s, RIC_S)
    if o > 0:
        ov.append((r[0], r[7], s, e, float(r[5]), o))
ov.sort(key=lambda x: -x[5])
print()
print("kits overlapping RIC chr11 block 93.37-126.36Mb:", len(ov))
for k in ov[:25]:
    print("  ", k[0], "|", k[1][:28], "|", k[2], "-", k[3], "|", k[4], "cM | overlap Mb", round(k[5] / 1e6, 1))
