# -*- coding: utf-8 -*-
# Independent replica of build.py:301-339 tier logic. Read-only on record/.
import json, re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
R='record/'
persons=json.load(open(R+'persons_joined.json',encoding='utf-8'))
events=json.load(open(R+'events.json',encoding='utf-8'))

MW=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
FW=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"

rows=[]
for p in persons:
    if p.get('living'): continue
    _sex=None; tier=None; why=None
    if p['ahn'] and p['ahn'][0]>1:
        _sex="M" if p['ahn'][0]%2==0 else "F"; tier=1
    elif p['ahn']==[1]:
        _sex="M"; tier=1
    if _sex is None:
        for _e in events:
            if _e.get('type')!='parentage': continue
            _pr=_e.get('parents') or []
            if len(_pr)==2:
                if _pr[0]==p['name']: _sex="M";tier=2;why=_e.get('event_id');break
                if _pr[1]==p['name']: _sex="F";tier=2;why=_e.get('event_id');break
    if _sex is None and ("née" in p['name'] or "nee " in p['name']):
        _sex="F"; tier=3
    if _sex is None:
        _given=p['name'].split(',')[0].split()[-1] if p['name'] else ""
        for _i,_e in enumerate(events):
            _q=_e.get('quote') or ""
            if _given and _given not in _q: continue
            _seg=_q[max(0,_q.find(_given)-70):_q.find(_given)+40]
            m=re.search(MW,_seg,re.I)
            if m:
                _sex="M";tier=4;why=("Mword",m.group(0),_e.get('event_id'),_i);break
            f1=re.search(FW,_seg,re.I)
            f2=re.search(_given+r"in\b",_q)
            if f1 or f2:
                _sex="F";tier=4
                why=("Fword" if f1 else "-in-REGEX",(f1.group(0) if f1 else f2.group(0)),_e.get('event_id'),_i)
                break
    rows.append((p['id'],p['name'],_sex,tier,why))

t4=[r for r in rows if r[3]==4]
print("SECTION A - tier-4 decisions (%d):"%len(t4))
for r in t4: print("  %-6s %-46s SEX=%s  %s"%(r[0],r[1][:46],r[2],r[4]))
print("  decided by -in regex:", sum(1 for r in t4 if r[4][0]=='-in-REGEX'))
print()
print("SECTION B - ged cross-check")
ged=open(R+'hunter-knotts.ged',encoding='utf-8').read().split('\n')
gsex={}
cur=None
for L in ged:
    if L.startswith('0 @') and L.endswith(' INDI'): cur=L.split('@')[1]
    elif L.startswith('1 SEX ') and cur: gsex[cur]=L[6:]
mism=0
for r in rows:
    g=gsex.get(r[0])
    if g!=r[2] and not (g is None and r[2] is None):
        print("  REPLICA MISMATCH",r[0],r[1],'replica',r[2],'ged',g); mism+=1
print("  replica reproduces ged SEX exactly:", mism==0, "(%d non-living persons)"%len(rows))
