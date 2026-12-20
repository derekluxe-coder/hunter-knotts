import json
p = json.load(open('record/persons.json', encoding='utf-8'))
persons = p if isinstance(p, list) else p.get('persons', p)
chart = {}
for x in persons:
    for a in (x.get('ahn') or []):
        chart.setdefault(a, []).append((x.get('person_id'), x.get('name')))
targets = [128, 129, 84, 85, 90, 91, 96, 97, 98, 99, 184, 185]
print('persons entries:', len(persons), '| distinct ahn occupied:', len(chart))
for t in targets:
    occ = chart.get(t)
    print(' ahn', t, '=>', 'OCCUPIED ' + str(occ) if occ else 'EMPTY')
print('')
for a in (64, 42, 45, 48, 49, 92, 32, 65, 130):
    print(' child ahn', a, '=>', chart.get(a))
