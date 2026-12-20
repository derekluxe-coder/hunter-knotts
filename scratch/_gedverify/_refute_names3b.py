# -*- coding: utf-8 -*-
import io, json, re
G = io.open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
PJ = {x['id']: x for x in json.load(io.open('record/persons_joined.json', encoding='utf-8'))}
cur, pairs = None, []
for i, l in enumerate(G, 1):
    m = re.match(r'^0 @(P\d+)@ INDI$', l)
    if m: cur = m.group(1); continue
    if l.startswith('1 NAME ') and cur: pairs.append((i, cur, l[7:])); cur = None

nee = [(ln,p,v) for ln,p,v in pairs if u'ée' in v or 'nee ' in v]
print('maiden-marker rows found: %d  (finding claimed 9)' % len(nee))
ok=0
for ln,p,v in nee:
    g=v.split('/')[0].strip(); s=v.split('/')[1]; src=PJ[p]['name']
    rt = (v.replace('/','')==src)
    maiden = src.rstrip(')').split()[-1]
    good = (s.rstrip(')')==maiden)
    ok += good
    print('  L%-4d %-6s SURN=%-11r maiden=%-11r surn_correct=%-5s roundtrip=%-5s GIVN=%r'
          %(ln,p,s,maiden,good,rt,g))
print('\nslashed token == maiden name: %d/%d' % (ok,len(nee)))
print('name_status for these:', {p: PJ[p].get('name_status') for _,p,_ in nee})
print('\nshare of non-living INDI affected: %d/163 = %.1f%%' % (len(nee), 100.0*len(nee)/163))
anc = [p for _,p,_ in nee if PJ[p].get('ahn')]
print('of which are ahnentafel ancestors:', {p: PJ[p]['ahn'] for p in anc})
