import json
d = json.load(open('dna/gedmatch/onetomany_20260919.json'))
data = {x['kit_num']: x for x in d['data']}
kits = ['A310366', 'A954645', 'A903399', 'JD8281456', 'AJ2063315', 'NL9754785',
        'A378882', 'M353603', 'T519069', 'M111017', 'LU2364942', 'DJ1701899',
        'DM9107470', 'CY4563149', 'FR4715221', 'A757442', 'A898205']
for k in kits:
    x = data.get(k)
    if x is None:
        print(k, 'NOT IN one-to-many pool')
        continue
    print(k, '|', x['name'], '| total', x['shared_cm'], '| largest', x['largest'],
          '| X', x['x_shared_cm'], '| Y', repr(x['Y_haplo']), '| mt', repr(x['MT_haplo']),
          '| ged', x['id_family'], '| gen', round(x['gen'], 2))
