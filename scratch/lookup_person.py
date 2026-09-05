import json
P = json.load(open('record/persons.json', encoding='utf-8'))
for p in P:
    if p.get('ahn') == 154:
        print('person_id:', p['id'], '| name:', p.get('name'))
        print('keys:', sorted(p.keys()))
        print('source_ids:', p.get('source_ids'))
print('--- log.md tail ---')
print(open('record/log.md', encoding='utf-8').read()[-600:])
