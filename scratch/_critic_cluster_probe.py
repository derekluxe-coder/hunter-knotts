import json
import re

d = json.load(open('dna/gedmatch/segments_20260919.json'))
segs = d['segments']
RIC_S, RIC_E = 93374276, 126360403
kits = {}
for r in segs:
    if r[2] != '11':
        continue
    s, e = int(r[3]), int(r[4])
    if min(e, RIC_E) - max(s, RIC_S) > 2000000:
        kits.setdefault(r[0], []).append((s, e, float(r[5]), r[7], r[9]))

om = json.load(open('dna/gedmatch/onetomany_20260919.json'))
rowsom = om['data']
bykit = {}
for r in rowsom:
    if isinstance(r, dict):
        bykit[r.get('kit_num')] = r

persons = json.load(open('record/persons.json'))
chart_surnames = set()
for p in persons:
    nm = (p.get('name') or '')
    for tok in re.findall(r"[A-Za-z']{3,}", nm):
        chart_surnames.add(tok.upper())

print('kits with >2Mb overlap of RIC block:', len(kits))
print()
hdr = 'kit | name | totalcM | largest | Yhaplo | email | chart-surname-hit'
print(hdr)
for k, v in sorted(kits.items(), key=lambda kv: -max(x[2] for x in kv[1])):
    nm = v[0][3]
    em = v[0][4]
    row = bykit.get(k, {})
    sur = nm.split()[-1].upper() if nm.split() else ''
    hit = 'YES' if sur in chart_surnames else ''
    print(k, '|', nm, '|', row.get('shared_cm'), '|', row.get('largest'), '|',
          row.get('Y_haplo'), '|', em, '|', hit)
    for s, e, cm, _, _ in v:
        print('      seg', s, '-', e, cm, 'cM')
print()
print('exact RIC breakpoint reuse (93374276 / 107640811 / 107670228 / 126360403):')
for k, v in kits.items():
    for s, e, cm, nm, em in v:
        for bp in (93374276, 107640811, 107670228, 126360403):
            if s == bp or e == bp:
                print('  ', k, nm, s, '-', e, '<- shares breakpoint', bp)
