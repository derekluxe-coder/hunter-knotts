# -*- coding: utf-8 -*-
import re, json, io
g = io.open(r'scratch\_gedverify\_audited_59bd9eb.ged', encoding='utf-8').read().split('\n')
d = json.load(io.open(r'record\persons_joined.json', encoding='utf-8'))
ppl = d['persons'] if isinstance(d, dict) and 'persons' in d else d
idx = {p['id']: p for p in ppl}

print('--- A: does GED NAME round-trip the JSON name string exactly?')
cur = None; bad = 0; checked = 0
for i, ln in enumerate(g, 1):
    ln = ln.rstrip('\r')
    m = re.match(r'^0 @(\w+)@ INDI', ln)
    if m: cur = m.group(1)
    m = re.match(r'^1 NAME (.*)$', ln)
    if m and cur in idx:
        flat = m.group(1).replace('/', '').strip()
        flat = re.sub(r'\s+', ' ', flat)
        want = re.sub(r'\s+', ' ', idx[cur]['name'].strip())
        checked += 1
        if flat != want:
            bad += 1
            print(u'  L%-5d %s  GED-flat=%r  JSON=%r' % (i, cur, flat, want))
print('  checked=%d  mismatches=%d' % (checked, bad))

print('\n--- B: lines 925-940 verbatim (claim: "Graves and Casey each have their own INDI records at L928/L936")')
for i in range(925, 941):
    print(u'  L%-5d %s' % (i, g[i-1].rstrip('\r')))

print('\n--- C: any INDI with surname Casey or Graves?')
for i, ln in enumerate(g, 1):
    ln = ln.rstrip('\r')
    if re.match(r'^1 NAME .*/(Casey|Graves|Johnson)/', ln):
        print(u'  L%-5d %s' % (i, ln))
