# -*- coding: utf-8 -*-
import json,re,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
pj=pj if isinstance(pj,list) else pj.get('persons',pj)
ev=json.load(open('record/events.json',encoding='utf-8'))
ev=ev if isinstance(ev,list) else ev.get('events',ev)
print("persons whose SEX came from tier 4 (surname-keyed quote scan):")
n=0
for p in pj:
    if p.get('living'): continue
    s=None
    if p['ahn'] and p['ahn'][0]>1: s='M' if p['ahn'][0]%2==0 else 'F'
    elif p['ahn']==[1]: s='M'
    if s is None:
        for e in ev:
            if e.get('type')!='parentage': continue
            pr=e.get('parents') or []
            if len(pr)==2:
                if pr[0]==p['name']: s='M'; break
                if pr[1]==p['name']: s='F'; break
    if s is None and ('née' in p['name'] or 'nee ' in p['name']): s='F'
    if s is not None: continue
    g=p['name'].split(',')[0].split()[-1] if p['name'] else ''
    for e in ev:
        q=e.get('quote') or ''
        if g and g not in q: continue
        seg=q[max(0,q.find(g)-70):q.find(g)+40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",seg,re.I): s='M'; src=e.get('event_id'); break
        if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",seg,re.I) or re.search(g+r"in\b",q): s='F'; src=e.get('event_id'); break
    if s:
        n+=1
        print(f"  {p['id']:6s} {p['name'][:45]:45s} -> {s}  from {src}  (that event is about: {[e for e in ev if e.get('event_id')==src][0].get('person_name')!r})")
print("total tier-4-decided:",n)
