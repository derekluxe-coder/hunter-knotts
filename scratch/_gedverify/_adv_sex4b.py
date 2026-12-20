# -*- coding: utf-8 -*-
import json,re,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
events=json.load(open('record/events.json',encoding='utf-8'))
MW=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
FW=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"
g="Brünner"
print("SECTION C - every event whose quote contains %r, in scan order:"%g)
for i,e in enumerate(events):
    q=e.get('quote') or ""
    if g not in q: continue
    seg=q[max(0,q.find(g)-70):q.find(g)+40]
    m=re.search(MW,seg,re.I); f=re.search(FW,seg,re.I); n=re.search(g+r"in\b",q)
    print("  idx=%-4d %-6s M=%-11s F=%-8s -in=%s"%(i,e.get('event_id'),
          m.group(0) if m else '-', f.group(0) if f else '-', n.group(0) if n else '-'))
print()
print("SECTION D - the E0070 segment that decides Anna Brunner:")
e=[x for x in events if x.get('event_id')=='E0070'][0]
q=e['quote']; seg=q[max(0,q.find(g)-70):q.find(g)+40]
print("  event type=%r person_name=%r"%(e.get('type'),e.get('person_name')))
print("  full quote: %r"%q)
print("  70/40 window: %r"%seg)
