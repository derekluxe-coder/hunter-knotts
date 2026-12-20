import json

d = json.load(open('scratch/_s22/_verify_adv/my_loc_alto_coords.xml', encoding='utf-8'))
key = list(d.keys())[0]
coords = d[key]['coords']
print('n terms', len(coords))

for needle in ['hut', 'clvin', 'llman', 'wolc', 'munci', 'mclaugh', 'enos', 'foster']:
    hits = [k for k in coords if needle in k.lower()]
    print(needle, '->', hits[:10])

# dump every entry for the matched terms
for needle in ['hut', 'clvin', 'llman', 'wolc', 'enos']:
    for k in coords:
        if needle in k.lower():
            for e in coords[k]:
                print('  ', repr(k), e['coordinates'], e.get('position'))
