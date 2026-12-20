# -*- coding: utf-8 -*-
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
events=json.load(open('record/events.json',encoding='utf-8'))
g='Brünner'
for e in events:
    q=e.get('quote') or ''
    if g not in q: continue
    eid=e.get('event_id')
    if eid not in ('E0070','E0077','E0101','E0102'): continue
    seg=q[max(0,q.find(g)-70): q.find(g)+40]
    m=re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",seg,re.I)
    m2=re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",seg,re.I) or re.search(g+r"in\b",q)
    verdict = 'M(%s)'%m.group(0) if m else ('F(%s)'%m2.group(0) if m2 else 'none')
    print('%s  window=%r'%(eid,seg))
    print('    -> build.py would yield %s\n'%verdict)
