import json
E = json.load(open('record/events.json', encoding='utf-8'))
for e in E:
    if e.get('event_id') in ('E0182','E0183','E0185','E0186','E0187','E0188','E0189','E0190','E0192','E0194'):
        print(json.dumps(e, indent=1)); print('=====')
P = json.load(open('record/persons.json', encoding='utf-8'))
for p in P:
    if p.get('ahn') in (154, 155) or 'Mildred' in str(p.get('name','')):
        print(p.get('id'), p.get('ahn'), p.get('name'), '| keys:', [k for k in p.keys()][:14])
