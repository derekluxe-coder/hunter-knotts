import json, re
ged = open('record/hunter-knotts.ged', encoding='utf-8').read()
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
ev = json.load(open('record/events.json', encoding='utf-8'))

print('=== German feminine -in surname forms in the SOURCE evidence ===')
pat = re.compile(r'\b\w*(?:ein|eel|ff|nn|chwing|Schew)\w*in\b')
hits = set()
for e in ev:
    for f in ('quote', 'basis', 'note'):
        t = e.get(f) or ''
        for m in re.finditer(r'\b(B\w+in|S\w+lin|Sch\w+in|Br\w+nnerin|Heinleinin)\b', t):
            hits.add(m.group(1))
print(sorted(hits))
print('present in .ged?', {h: (h in ged) for h in sorted(hits)})

print()
print('=== any structured given/surname field anywhere in record/*.json ===')
import glob
for f in glob.glob('record/*.json'):
    txt = open(f, encoding='utf-8').read()
    found = sorted({k for k in ('"given"', '"surname"', '"surn"', '"givn"', '"first_name"', '"last_name"', '"maiden"', '"maiden_name"', '"name_status"', '"aka"', '"alias"') if k in txt})
    if found:
        print(' ', f, found)

print()
print('=== name_status person: is any of it in the .ged? ===')
p150 = json.load(open('record/persons.json', encoding='utf-8'))
for p in p150:
    if p.get('name_status'):
        print('  persons.json id=', p.get('id'), 'name=', repr(p['name']))
        print('  name_status len=', len(p['name_status']))
        print('  NOTE tags anywhere in .ged:', len(re.findall(r'^\d NOTE', ged, re.M)))
        snippet = p['name_status'][:40]
        print('  name_status text in .ged:', snippet in ged)

print()
print('=== SUBM record verbatim ===')
lines = ged.split('\n')
for i, l in enumerate(lines[:13], 1):
    print('  L%d  %s' % (i, l))

print()
print('=== 2 SURN / 2 GIVN / 2 NICK / 2 NSFX counts ===')
for t in ('SURN', 'GIVN', 'NICK', 'NSFX', 'SPFX', 'NPFX', 'TYPE', 'NOTE', 'ALIA'):
    print('  %-5s %d' % (t, len(re.findall(r'^\d %s\b' % t, ged, re.M))))
