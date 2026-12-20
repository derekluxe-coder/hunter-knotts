import json
om = json.load(open('dna/gedmatch/onetomany_20260919.json'))['data']
tel = [x for x in om if x['email'] == 'trw****@telus.net']
print('one-to-many kits under email trw****@telus.net:', len(tel))
for x in tel:
    print('  ', x['kit_num'], '|', x['name'], '| total', x['shared_cm'], '| largest', x['largest'],
          '| X', x['x_shared_cm'], '| Y', repr(x['Y_haplo']), '| mt', repr(x['MT_haplo']),
          '| ged', x['id_family'], '| sex', x['sex'], '| kit_type', x['kit_type'], '| days', x['days'])

seg = json.load(open('dna/gedmatch/segments_20260919.json'))['segments']
tels = [s for s in seg if s[9] == 'trw****@telus.net']
print()
print('segment rows under that email:', len(tels))
for s in tels:
    print('  ', s[0], s[7], 'chr', s[2], int(s[3]), int(s[4]), 'cM', s[5])

# does the chr-11 cluster hold both?
cl = json.load(open('dna/gedmatch/TRIANGULATION_CLUSTERS.json'))
c = [x for x in cl if x['chr'] == '11'][0]
kits = [m['kit'] for m in c['members']]
print()
print('chr11 pile member rows', len(kits), 'distinct kits', len(set(kits)))
print('A310366 in pile:', 'A310366' in kits, '| A898205 in pile:', 'A898205' in kits)
