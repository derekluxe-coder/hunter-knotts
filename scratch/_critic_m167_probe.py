import json

om = json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']
seg = json.load(open('dna/gedmatch/segments_20260919.json'))['segments']
m = [r for r in om if 'M167' in (r.get('Y_haplo') or '')]
print('rows reading R-M167:', len(m))
for r in m:
    k = r.get('kit_num')
    print(' kit', k, '|', r.get('name'), '|', r.get('shared_cm'), 'cM | largest', r.get('largest'),
          '| email', r.get('email'), '| src', r.get('source'))
    for s in [x for x in seg if x[0] == k]:
        print('      chr', s[2], s[3], '-', s[4], s[5], 'cM')
print()
dfz = [r for r in om if (r.get('Y_haplo') or '') in ('R-Z209', 'R-Z198', 'R-DF27', 'R-Z195')]
print('upstream DF27-branch rows:', [(r.get('kit_num'), r.get('name'), r.get('shared_cm'), r.get('Y_haplo')) for r in dfz])
