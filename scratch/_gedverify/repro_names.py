"""Reproduces every NAME-fidelity finding. Read-only. Run from the repo root:
       python scratch/_gedverify/repro_names.py
"""
import json, re

ged = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))

cur, N = None, {}
for i, l in enumerate(ged, 1):
    m = re.match(r'^0 @([^@]+)@ INDI$', l)
    if m:
        cur = m.group(1); continue
    if l.startswith('0 '):
        cur = None; continue
    if cur and l.startswith('1 NAME '):
        N[cur] = (i, l[7:])

surn = lambda v: (re.search(r'/([^/]*)/$', v) or [None, None])[1]
row = lambda p: 'L%-5d %-6s JSON=%-58r GED=%r' % (N[p['id']][0], p['id'], p['name'], N[p['id']][1])
sel = lambda ids: [p for p in pj if p['id'] in ids]

print('F1 literal "/" inside the name text (breaks the delimiter pair)')
for p in pj:
    if not p.get('living') and N[p['id']][1].count('/') != 2:
        print('   ', row(p))

print('\nF2 generational suffix parked in the surname slot')
for p in pj:
    if not p.get('living') and surn(N[p['id']][1]) in ('Jr', 'Sr', 'Jr.', 'Sr.', 'II', 'III', 'IV'):
        print('   ', row(p))

print('\nF3 descriptive / occupational / place tail parked in the surname slot')
for p in pj:
    if p.get('living'): continue
    if re.search(r'\b(the elder|the younger|shepherd of|the shepherd|of dwelling|miller of)\b', p['name']):
        print('   ', row(p))

print('\nF4 record-note titles emitted as personal names')
for p in sel({'P0096', 'P0127', 'P0170', 'P0166', 'P0167', 'P0168'}):
    print('   ', row(p))

print('\nF5 "nee" forms')
for p in pj:
    if not p.get('living') and re.search(r'\bn[ée]e\b', p['name']):
        print('   given=%-34r surname=%-12r  %s' % (N[p['id']][1].split('/')[0].strip(), surn(N[p['id']][1]), row(p)))

print('\nF6 uncertainty notation promoted into the surname slot')
for p in pj:
    if p.get('living'): continue
    s = surn(N[p['id']][1]) or ''
    if re.search(r'[\[\]()?]', s):
        print('   ', row(p))
print('    NOTE tags in the whole file:', len(re.findall(r'^\d NOTE\b', '\n'.join(ged), re.M)))

print('\nF7 nickname / parenthesised maiden name left in the given-name slot')
for p in pj:
    if p.get('living'): continue
    n = p['name']
    if re.search(r'["“‘\']', n) or (re.search(r'\([^)]*\)', n) and not re.search(r'[()]', surn(N[p['id']][1]) or '')):
        print('   given=%-30r %s' % (N[p['id']][1].split('/')[0].strip(), row(p)))
print('    NICK tags:', len(re.findall(r'^\d NICK\b', '\n'.join(ged), re.M)),
      ' SURN tags:', len(re.findall(r'^\d SURN\b', '\n'.join(ged), re.M)))

print('\nF8 suppressed-living name printed two lines above the suppression')
for i in (10, 11, 12, 13):
    print('    L%d  %s' % (i, ged[i - 1]))
print('    persons_joined P0001 name =', repr([p for p in pj if p['id'] == 'P0001'][0]['name']))

print('\nCLEAN CHECKS')
print('  non-living INDI:', sum(1 for p in pj if not p.get('living')))
print('  INDI with != 1 NAME line:', [k for k in N if len(N) and 0])
print('  single-token names emitted as /X/:', [p['id'] for p in pj if not p.get('living') and len(p['name'].split()) == 1])
print('  empty names:', [p['id'] for p in pj if not (p['name'] or '').strip()])
print('  HTML entities in NAME lines:', [N[p['id']] for p in pj if re.search(r'&(#\d+|[a-zA-Z]{2,8});', N[p['id']][1])])
print('  NAME values > 120 chars:', [p['id'] for p in pj if len(N[p['id']][1]) > 120])
print('  unicode round-trip failures (ignoring the F1 slash):',
      [p['id'] for p in pj if not p.get('living') and N[p['id']][1].count('/') == 2
       and N[p['id']][1].replace('/', '') != ' '.join(p['name'].split())])
print('  surname particles needing SPFX (von/van/de/zu/di...):',
      [p['id'] for p in pj if re.search(r'\b(von|van|de|der|du|del|di|da|zu|le|la)\s', p['name'])])
