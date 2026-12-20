# -*- coding: utf-8 -*-
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
R='record/'
persons=json.load(open(R+'persons_joined.json',encoding='utf-8'))
events=json.load(open(R+'events.json',encoding='utf-8'))

tier={}
sexof={}
for p in persons:
    if p.get('living'):
        tier[p['id']]='LIVING-U'; sexof[p['id']]='U'; continue
    _sex=None; t=None
    if p['ahn'] and p['ahn'][0]>1:
        _sex="M" if p['ahn'][0]%2==0 else "F"; t=1
    elif p['ahn']==[1]:
        _sex="M"; t=1
    if _sex is None:
        for _e in events:
            if _e.get("type")!="parentage": continue
            _pr=_e.get("parents") or []
            if len(_pr)==2:
                if _pr[0]==p["name"]: _sex="M"; t=2; break
                if _pr[1]==p["name"]: _sex="F"; t=2; break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex="F"; t=3
    if _sex is None:
        _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
        for _e in events:
            _q=_e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I):
                _sex="M"; t=4; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) \
               or re.search(_given+r"in\b",_q):
                _sex="F"; t=4; break
    tier[p['id']]=t; sexof[p['id']]=_sex

from collections import Counter
print("TIER TALLY:", Counter(tier.values()))
print()
byname={}
for p in persons: byname.setdefault(p['name'],[]).append(p['id'])

def events_for(p):
    hits=[]
    for e in events:
        if e.get('person_name')==p['name'] or (p['ahn'] and e.get('person_ahn') in p['ahn']):
            hits.append(e)
    return hits

def events_mentioning(p):
    hits=[]
    for e in events:
        blob=json.dumps(e,ensure_ascii=False)
        if p['name'] in blob: hits.append(e)
    return hits

print("=== TIER 3 (née) PERSONS ===")
for p in persons:
    if tier.get(p['id'])==3:
        own=events_for(p); men=events_mentioning(p)
        print(f"{p['id']}  {p['name']!r}  SEX={sexof[p['id']]}")
        print(f"    own events (person_name/ahn match): {len(own)} {[e['event_id'] for e in own]}")
        print(f"    events mentioning name anywhere   : {len(men)} {[e['event_id'] for e in men]}")
        print(f"    person source_ids                 : {p.get('source_ids')}")
        print(f"    ahn={p.get('ahn')}  father={p.get('father_id')} mother={p.get('mother_id')}")
        for e in men:
            q=(e.get('quote') or '')[:200]
            print(f"      {e['event_id']} type={e.get('type')} quote={q!r}")
        print()

print("=== TIER 4 (quote regex) PERSONS: is the matched quote from an event ABOUT this person? ===")
for p in persons:
    if tier.get(p['id'])!=4: continue
    _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
    hit=None
    for _e in events:
        _q=_e.get("quote") or ""
        if _given and _given not in _q: continue
        _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I): hit=(_e,'M'); break
        if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) or re.search(_given+r"in\b",_q): hit=(_e,'F'); break
    e,s=hit
    own = (e.get('person_name')==p['name']) or (p['ahn'] and e.get('person_ahn') in p['ahn'])
    print(f"{p['id']} {p['name']!r} -> {s} from {e['event_id']} (about {e.get('person_name')!r} ahn={e.get('person_ahn')}) OWN={bool(own)}")
