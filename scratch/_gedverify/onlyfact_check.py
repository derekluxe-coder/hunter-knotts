import json

pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
only = [p for p in pj if p.get('marriage') and not any(p.get(k) for k in ('birth', 'death', 'burial'))]
print('persons whose ONLY dated vital in the database is the marriage:', len(only))
for p in only[:40]:
    print('  ', p['id'], p['name'][:38], p['marriage']['date'], '|', (p['marriage']['place'] or '-')[:40])
