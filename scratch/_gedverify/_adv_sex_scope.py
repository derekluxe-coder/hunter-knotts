# -*- coding: utf-8 -*-
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
persons=json.load(open('record/persons_joined.json',encoding='utf-8'))
events=json.load(open('record/events.json',encoding='utf-8'))
def tier(p):
    _sex=None;why=None
    if p['ahn'] and p['ahn'][0]>1: return ("M" if p['ahn'][0]%2==0 else "F"),"t1"
    if p['ahn']==[1]: return "M","t1"
    for _e in events:
        if _e.get("type")!="parentage": continue
        _pr=_e.get("parents") or []
        if len(_pr)==2:
            if _pr[0]==p["name"]: return "M","t2:"+str(_e.get('event_id'))
            if _pr[1]==p["name"]: return "F","t2:"+str(_e.get('event_id'))
    if "née" in p["name"] or "nee " in p["name"]: return "F","t3"
    _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
    for _e in events:
        _q=_e.get("quote") or ""
        if _given and _given not in _q: continue
        _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
        m=re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I)
        if m: return "M","t4M:%s:%s"%(_e.get('event_id'),m.group(0))
        m2=re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) or re.search(_given+r"in\b",_q)
        if m2: return "F","t4F:%s"%_e.get('event_id')
    return None,"none"
t4=[]
for p in persons:
    if p.get('living'): continue
    s,w=tier(p)
    if w.startswith('t4'): t4.append((p['id'],p['name'],s,w))
print("persons whose SEX came from tier 4 (quote scan): %d"%len(t4))
for r in t4: print("   %-6s %-45r %-2s %s"%(r[0],r[1],r[2],r[3]))
