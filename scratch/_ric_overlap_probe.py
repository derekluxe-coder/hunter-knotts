import json
d = json.load(open('dna/gedmatch/segments_20260919.json'))
segs = [s for s in d['segments'] if s[2] == '11']
ric = [(93374276, 107640811), (107670228, 126360403)]
print('chr11 segment rows total:', len(segs), 'distinct kits', len(set(s[0] for s in segs)))
out = []
for s in segs:
    if s[0] == 'A898205':
        continue
    a, b = int(s[3]), int(s[4])
    for rs, re_ in ric:
        ov = min(b, re_) - max(a, rs)
        if ov is not None and ov > 0:
            out.append((round(ov / 1e6, 1), s[0], s[7], a, b, s[5], str(rs // 10**6) + '-' + str(re_ // 10**6) + 'Mb'))
out.sort(reverse=True)
print('rows overlapping a RIC segment:', len(out), ' distinct kits:', len(set(o[1] for o in out)))
for o in out:
    print(o)
