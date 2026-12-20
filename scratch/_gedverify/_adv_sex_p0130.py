# -*- coding: utf-8 -*-
import json, io, re, sys
sys.stdout.reconfigure(encoding='utf-8')

ged = io.open('record/hunter-knotts.ged', encoding='utf-8-sig').read().split('\n')
print("[1] GEDCOM record for P0130 (record/hunter-knotts.ged):")
for i,l in enumerate(ged):
    if l.strip() == '0 @P0130@ INDI':
        j=i
        while j < len(ged) and not (j>i and ged[j].startswith('0 ')):
            print("  %d| %s" % (j+1, ged[j])); j+=1
        break
print("[1b] GEDCOM record for P0157:")
for i,l in enumerate(ged):
    if l.strip() == '0 @P0157@ INDI':
        j=i
        while j < len(ged) and not (j>i and ged[j].startswith('0 ')):
            print("  %d| %s" % (j+1, ged[j])); j+=1
        break

evs = json.load(io.open('record/events.json', encoding='utf-8'))
if isinstance(evs, dict): evs = evs.get('events', evs)
print("\n[2] every event quote in events.json mentioning 'Brünner' AND a sex word:")
for k,e in enumerate(evs):
    q = e.get('quote') or ''
    if 'Brünner' in q:
        hits = re.findall(r'\b(filius|filia|Adolescens|Virgo|viduus|vidua|honestus|pudica|Br(?:ü|u)nnerin|Hausmutter|Hausvater)\b', q, re.I)
        print("  idx=%3d %s hits=%s" % (k, e.get('event_id'), sorted(set(h.lower() for h in hits))))
        print("      %s" % q[:220])

# --- replay tier 4 exactly as build.py lines 321-337 ---
pj = json.load(io.open('record/persons_joined.json', encoding='utf-8'))
if isinstance(pj, dict): pj = pj.get('persons', pj)
p = [x for x in pj if x['id']=='P0130'][0]
_given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
print("\n[3] tier-4 replay: person name=%r  ->  _given=%r  (surname, not given name)" % (p['name'], _given))
for k,_e in enumerate(evs):
    _q = _e.get("quote") or ""
    if _given and _given not in _q: continue
    _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
    if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I):
        print("  BREAK at idx=%d %s -> SEX M   matched=%s" % (k,_e.get('event_id'),
              re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I).group(0)))
        print("  window: %r" % _seg); break
    if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) or re.search(_given + r"in\b", _q):
        print("  BREAK at idx=%d %s -> SEX F" % (k,_e.get('event_id'))); print("  window: %r" % _seg); break

print("\n[4] what the person's OWN events say (P0130 / P0157 in persons_joined.json):")
for pid in ('P0130','P0157'):
    q = [x for x in pj if x['id']==pid][0]
    print("  %s name=%r role=%r ahn=%r" % (pid, q['name'], q.get('role'), q.get('ahn')))
    for e in q.get('events') or []:
        print("      %s %s %s | %s" % (e.get('event_id'), e.get('date'), e.get('type'), (e.get('quote') or '')[:160]))
    for n in q.get('notes') or []:
        print("      NOTE: %s" % n[:200])
