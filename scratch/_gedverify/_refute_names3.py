# -*- coding: utf-8 -*-
import io, json, re
G = io.open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
PJ = {x['id']: x for x in json.load(io.open('record/persons_joined.json', encoding='utf-8'))}

# walk the GEDCOM, pair every INDI xref with its 1 NAME value
cur, pairs = None, []
for i, l in enumerate(G, 1):
    m = re.match(r'^0 @(P\d+)@ INDI$', l)
    if m: cur = m.group(1); continue
    if l.startswith('1 NAME ') and cur: pairs.append((i, cur, l[7:])); cur = None
print('INDI/NAME pairs:', len(pairs))

# TEST 1 -- ROUND-TRIP FIDELITY: does stripping the slashes give back the JSON name byte-for-byte?
mismatch = 0
for ln, pid, val in pairs:
    src = PJ[pid]['name']
    if PJ[pid].get('living'):
        continue
    if val.replace('/', '') != src:
        mismatch += 1
        print('  MISMATCH L%d %s ged=%r json=%r' % (ln, pid, val.replace('/', ''), src))
print('TEST1 non-living name-text mismatches vs persons_joined.json:', mismatch)

# TEST 2 -- the nee rows specifically
nee = [(ln, pid, v) for ln, pid, v in pairs if 'ee' in v and ('nee ' in v or u'ée' in v)]
print('\nTEST2 rows whose name carries a maiden-name marker:', len(nee))
for ln, pid, v in nee:
    g = v.split('/')[0].strip(); s = v.split('/')[1]
    src = PJ[pid]['name']
    print('  L%-4d %-6s GIVN=%-26r SURN=%-12r | json=%r | roundtrip_ok=%s'
          % (ln, pid, g, s, src, v.replace('/', '') == src))

# TEST 3 -- is the slashed token the MAIDEN name (the genealogically correct SURN)?
ok = sum(1 for ln, pid, v in nee if v.split('/')[1].rstrip(')') == PJ[pid]['name'].split()[-1].rstrip(')'))
print('\nTEST3 rows where the slashed surname == the maiden name (correct SURN choice): %d/%d' % (ok, len(nee)))

# TEST 4 -- does the source of truth hold any structured given/surname to be unfaithful TO?
keys = set()
for x in PJ.values(): keys |= set(x.keys())
print('\nTEST4 every key present anywhere in persons_joined.json:\n ', sorted(keys))
print('  given/surname decomposition present in source?',
      any(k in keys for k in ('given', 'givn', 'surname', 'surn', 'maiden', 'married_name', 'name_parts')))
