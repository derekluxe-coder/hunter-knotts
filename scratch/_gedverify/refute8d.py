import json

old = json.load(open('scratch/_gedverify/audited_sources.json', encoding='utf-8'))
print('AUDITED SNAPSHOT (299 sources), the artifact the finding is about')
eq = sum(1 for x in old if x.get('image') == x['id'])
ne = sum(1 for x in old if x.get('image') and x['image'] != x['id'])
nul = sum(1 for x in old if not x.get('image'))
print('  image==id %d   image!=id %d   image null %d   (finding claimed "297 equal")' % (eq, ne, nul))
bad = [x for x in old if (not x.get('image')) or (not x.get('on_server'))]
urn = [x for x in bad if not x['id'].startswith('media/')]
print('  OBJE with image falsy or on_server falsy: %d   (finding claimed 31)' % len(bad))
print('  of those, id is a URN not a path: %d   (finding claimed 27)' % len(urn))
sup = [x for x in old if x.get('superseded_by')]
print('  superseded sources: %d   (finding claimed 6)' % len(sup))
