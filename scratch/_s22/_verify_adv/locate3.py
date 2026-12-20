import json

d = json.load(open('scratch/_s22/_verify_adv/my_loc_alto_coords.xml', encoding='utf-8'))
coords = d[list(d.keys())[0]]['coords']
S = 0.2527  # alto -> image px scale, derived from wolcott/melvina line
for t in ['page', 'palladium', 'monday', 'april', 'richmond', 'suing', 'western', 'union']:
    if t in coords:
        for e in coords[t][:4]:
            x, y, w, h = e['coordinates']
            print('%-10s alto=%s  img=(%d,%d,%d,%d)' % (t, e['coordinates'], x*S, y*S, w*S, h*S))
    else:
        print(t, 'ABSENT')
