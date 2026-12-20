import json

d = json.load(open('dna/gedmatch/segments_20260919.json'))
segs = d['segments']
om = json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']

targets = ['Carolyn Carr', 'Julia Carr', 'Janet Jones Conley', 'Stephen Stephens']
name2kit = {}
for r in om:
    nm = r.get('name') or ''
    for t in targets:
        if t.lower() in nm.lower():
            name2kit.setdefault(t, []).append((r.get('kit_num'), nm, r.get('shared_cm'), r.get('largest'), r.get('Y_haplo'), r.get('email')))
for t in targets:
    print('==', t, '->', name2kit.get(t))
    for kit, nm, cm, lg, y, em in name2kit.get(t, []):
        rs = [r for r in segs if r[0] == kit]
        for r in rs:
            print('     chr', r[2], r[3], '-', r[4], r[5], 'cM')
        if not rs:
            print('     (no segment rows captured)')

print()
print('--- all TREE_CHART_OVERLAPS cousins and their chr assignments ---')
tco = json.load(open('dna/gedmatch/TREE_CHART_OVERLAPS.json'))
cous = {}
for row in tco:
    cous.setdefault((row['cousin'], row['cm'], row['surname'], row['chart_person']), 0)
    cous[(row['cousin'], row['cm'], row['surname'], row['chart_person'])] += 1
for k, v in cous.items():
    print(k, 'rows=', v)
