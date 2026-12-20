# -*- coding: utf-8 -*-
import json,re,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
events=json.load(open('record/events.json',encoding='utf-8'))
for eid in ('E0101','E0102','E0199'):
    e=[x for x in events if x.get('event_id')==eid][0]
    print("%s type=%s person=%r"%(eid,e.get('type'),e.get('person_name')))
    print("   quote: %r"%(e.get('quote') or '')[:300]); print()
print("SECTION E - FAM membership of P0130 (Anna Brunner) in the published ged")
ged=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
cur=None
for i,L in enumerate(ged):
    if L.startswith('0 @') and L.endswith(' FAM'): cur=L
    if 'P0130' in L and cur and not L.endswith('INDI'):
        print("   line %d in %s : %s"%(i+1,cur,L))
print()
print("SECTION F - is the -in branch structurally unreachable? Replay with M-words disabled")
MW=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
FW=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"
g="Brünner"
for i,e in enumerate(events):
    q=e.get('quote') or ""
    if g not in q: continue
    seg=q[max(0,q.find(g)-70):q.find(g)+40]
    if re.search(MW,seg,re.I) or re.search(FW,seg,re.I): continue
    if re.search(g+r"in\b",q):
        print("   idx=%d %s : -in regex fires ALONE (no M-word, no F-word in window)"%(i,e.get('event_id')))
        print("      -> branch is REACHABLE; it is pre-empted by event order, not by structure")
