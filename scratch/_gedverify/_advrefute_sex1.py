# -*- coding: utf-8 -*-
import json, re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

G = open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
print("=== [1] the published bytes ===")
for i,l in enumerate(G,1):
    if l == '0 @P0130@ INDI' or l == '0 @P0157@ INDI':
        for j in range(i, min(i+14, len(G)+1)):
            if j>i and G[j-1].startswith('0 '): break
            print(f"{j:5d}| {G[j-1]}")
        print("  ...")

print("\n=== [2] persons_joined records (no 'sex' field anywhere?) ===")
pj = json.load(open('record/persons_joined.json', encoding='utf-8'))
pj = pj if isinstance(pj, list) else pj.get('persons', pj)
print("any person object carrying an explicit 'sex' key:",
      sum(1 for r in pj if 'sex' in r), "of", len(pj))
for r in pj:
    if r['id'] in ('P0130','P0157'):
        print(" ", r['id'], repr(r['name']), "ahn=", r['ahn'], "role=", r.get('role'),
              "events=", [e['event_id'] for e in r.get('events',[])])

print("\n=== [3] replay build.py tier-4 EXACTLY (lines 327-337) for P0130 ===")
events = json.load(open('record/events.json', encoding='utf-8'))
events = events if isinstance(events, list) else events.get('events', events)
p = [r for r in pj if r['id']=='P0130'][0]
_given = p["name"].split(",")[0].split()[-1] if p["name"] else ""
print("  _given (variable named 'given', actually holds) =", repr(_given))
_sex = None
for n,_e in enumerate(events):
    _q = _e.get("quote") or ""
    if _given and _given not in _q:
        continue
    _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
    m_m = re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I)
    m_f = re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I) or re.search(_given + r"in\b", _q)
    if m_m:
        print(f"  idx {n:3d} {_e.get('event_id')}  -> BREAK, SEX=M  trigger={m_m.group(0)!r}")
        print(f"        window: {_seg}")
        print(f"        whole quote belongs to: person_name={_e.get('person_name')!r} type={_e.get('type')!r}")
        _sex='M'; break
    if m_f:
        print(f"  idx {n:3d} {_e.get('event_id')}  -> BREAK, SEX=F"); _sex='F'; break
print("  tier-4 result for P0130 =", _sex)

print("\n=== [4] events that quote HER and what they say ===")
for _e in events:
    q = _e.get('quote') or ''
    if 'Brünnerin' in q or ('Anna Brünner' in q):
        print(f"  {_e.get('event_id')} [{_e.get('type')}] person_name={_e.get('person_name')!r} date={_e.get('date')}")
        print(f"      quote: {q[:220]}")

print("\n=== [5] would tier 4 have found F later, had it not broken? ===")
for n,_e in enumerate(events):
    _q = _e.get("quote") or ""
    if _given and _given not in _q: continue
    _seg = _q[max(0, _q.find(_given) - 70): _q.find(_given) + 40]
    mm = bool(re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b", _seg, re.I))
    ff = bool(re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b", _seg, re.I)) or bool(re.search(_given + r"in\b", _q))
    if mm or ff:
        print(f"  idx {n:3d} {_e.get('event_id'):6s} M={mm} F={ff}  person_name={_e.get('person_name')!r}")

print("\n=== [6] FAM structure: is P0130 a WIFE/HUSB anywhere? ===")
cur=None
for i,l in enumerate(G,1):
    if l.startswith('0 @F'): cur=l.split()[1]
    if re.match(r'^1 (HUSB|WIFE|CHIL) @P0130@|^1 (HUSB|WIFE|CHIL) @P0157@', l):
        print(f"  {i:5d}| {cur} {l}")
