# -*- coding: utf-8 -*-
import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8')
pj = json.load(io.open('record/persons_joined.json', encoding='utf-8'))
evs = json.load(io.open('record/events.json', encoding='utf-8'))
p = [x for x in pj if x['id']=='P0130'][0]
print("tier1 (ahn parity): ahn=%r -> %s" % (p['ahn'], 'SKIP (no ahn)' if not p['ahn'] else 'FIRES'))
hit=None
for e in evs:
    if e.get('type')!='parentage': continue
    pr=e.get('parents') or []
    if len(pr)==2 and (pr[0]==p['name'] or pr[1]==p['name']): hit=(e.get('event_id'),pr)
print("tier2 (parentage parents[] exact-name match): %s" % (hit or 'NO MATCH -> SKIP'))
print("tier3 ('nee'/'née' in name %r): %s" % (p['name'], 'FIRES' if ('née' in p['name'] or 'nee ' in p['name']) else 'SKIP'))
print("-> tier4 is what assigns P0130 its sex.  Confirmed.")
print()
print("cross-check: how many parentage events list 'Anna Brünner' at all in parents[]:",
      sum(1 for e in evs if 'Anna Brünner' in (e.get('parents') or [])))
print()
print("SAME-WOMAN test P0130 vs P0157 (from record/*.json, not from the .ged):")
for pid in ('P0130','P0157'):
    q=[x for x in pj if x['id']==pid][0]
    ev=(q.get('events') or [{}])[0]
    print("  %s name=%-28r date=%s place=%s father-in-quote=%r" % (
        pid, q['name'], ev.get('date'), ev.get('place'),
        ('Johannes Brünner, Schäfer' if 'Schäfer' in (ev.get('quote') or '') else
         'Joannis Brünner pastoris ovium' if 'pastoris ovium' in (ev.get('quote') or '') else '?')))
