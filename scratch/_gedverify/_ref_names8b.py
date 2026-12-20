# -*- coding: utf-8 -*-
import re, json, io
G = r'scratch\_gedverify\_audited_59bd9eb.ged'
g = io.open(G, encoding='utf-8').read().split('\n')

targets = [177,312,424,468,579,598,608,749,875,885,936]
# find the owning INDI xref for each cited NAME line
cur = None
owner = {}
for i, ln in enumerate(g, 1):
    m = re.match(r'^0 @(\w+)@ INDI', ln)
    if m: cur = m.group(1)
    if i in targets: owner[i] = (cur, ln.rstrip('\r'))
for i in targets:
    print('L%-5d %-8s %s' % (i, owner[i][0], owner[i][1]))
print()

pj = json.load(io.open(r'record\persons.json', encoding='utf-8'))
ppl = pj['persons'] if isinstance(pj, dict) and 'persons' in pj else pj
if isinstance(ppl, dict): ppl = list(ppl.values())
idx = {}
for p in ppl:
    pid = p.get('id') or p.get('pid') or p.get('person_id')
    idx[pid] = p
print('persons.json keys sample:', sorted(ppl[0].keys()))
print()
for i in targets:
    x = owner[i][0]
    p = idx.get(x)
    if p is None:
        print('L%-5d %s -> NOT FOUND in persons.json' % (i, x)); continue
    print(u'L%-5d %s  given=%r  surname=%r  name=%r  nick=%r' % (
        i, x, p.get('given'), p.get('surname'), p.get('name'), p.get('nickname')))
