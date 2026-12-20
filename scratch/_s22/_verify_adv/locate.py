import json, re

p = 'scratch/_s22/_verify_adv/my_loc_alto_coords.xml'
d = json.load(open(p, encoding='utf-8'))
key = list(d.keys())[0]
coords = d[key]['coords']

maxx = maxy = 0
for term, lst in coords.items():
    for e in lst:
        x, y, w, h = e['coordinates']
        maxx = max(maxx, x + w)
        maxy = max(maxy, y + h)
print('ALTO coord extent:', maxx, maxy)

for t in ['Mclvina', 'Hutscn', 'Gllman', 'Wolcott', 'foster', 'Muncie', 'McLaughlin', 'Enos']:
    if t in coords:
        for e in coords[t]:
            print(t, e['coordinates'])
    else:
        print(t, 'ABSENT')
