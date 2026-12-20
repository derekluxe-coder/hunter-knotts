# -*- coding: utf-8 -*-
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
REC='record/'
persons=json.load(open(REC+'persons_joined.json',encoding='utf-8'))
events=json.load(open(REC+'events.json',encoding='utf-8'))
P={p['id']:p for p in persons}

def tier_sex(p, trace=False):
    _sex=None; why=None
    if p['ahn'] and p['ahn'][0]>1:
        _sex="M" if p['ahn'][0]%2==0 else "F"; why="tier1 ahn parity"
    elif p['ahn']==[1]:
        _sex="M"; why="tier1 ahn==[1]"
    if _sex is None:
        for _e in events:
            if _e.get("type")!="parentage": continue
            _pr=_e.get("parents") or []
            if len(_pr)==2:
                if _pr[0]==p["name"]: _sex="M"; why="tier2 father in "+str(_e.get('event_id')); break
                if _pr[1]==p["name"]: _sex="F"; why="tier2 mother in "+str(_e.get('event_id')); break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex="F"; why="tier3 nee"
    if _sex is None:
        _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
        for _e in events:
            _q=_e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
            m=re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I)
            if m:
                _sex="M"; why="tier4 MALE word %r in %s"%(m.group(0),_e.get('event_id')); break
            m2=re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) or re.search(_given+r"in\b",_q)
            if m2:
                _sex="F"; why="tier4 FEMALE %r in %s"%(m2.group(0),_e.get('event_id')); break
    return _sex, why, (p["name"].split(",")[0].split()[-1] if p["name"] else "")

for pid in ('P0130','P0157','P0131'):
    p=P[pid]
    s,why,g=tier_sex(p)
    print("%s  name=%r  ahn=%s  _given=%r  -> SEX %s   (%s)"%(pid,p['name'],p['ahn'],g,s,why))
print()
# Which event does the loop hit first for _given='Brünner', and what do the other Brünner quotes say?
g='Brünner'
hits=[]
for i,e in enumerate(events):
    q=e.get('quote') or ''
    if g not in q: continue
    seg=q[max(0,q.find(g)-70): q.find(g)+40]
    male=re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",seg,re.I)
    fem=re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",seg,re.I) or re.search(g+r"in\b",q)
    hits.append((i,e.get('event_id'),bool(male),male.group(0) if male else None,bool(fem),fem.group(0) if fem else None,seg))
print("events whose quote contains %r: %d"%(g,len(hits)))
for h in hits[:14]:
    print("  idx=%-4d %-6s male=%-5s %-12s fem=%-5s %-12s"%(h[0],h[1],h[2],h[3],h[4],h[5]))
    print("      seg: %s"%h[6].replace('\n',' '))
print()
print("FIRST DECIDING EVENT:")
for h in hits:
    if h[2]: print("   MALE first at idx=%d %s word=%r"%(h[0],h[1],h[3])); break
    if h[4]: print("   FEMALE first at idx=%d %s word=%r"%(h[0],h[1],h[5])); break
