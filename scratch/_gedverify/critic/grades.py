import json
ev={e['event_id']:e for e in json.load(open('record/events.json',encoding='utf-8'))}
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
for eid in ('E0281','E0282'):
    e=ev.get(eid)
    print(eid,e.get('type'),e.get('date'),e.get('date_precision'),'confidence=',e.get('confidence'))
    print('   place:',e.get('place'))
    print('   quote:',str(e.get('quote'))[:200].replace('\n',' '))
print()
for pid in ('P0023','P0017'):
    p=pj[pid]; print(pid,p['name'],'ahn',p.get('ahn'))
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f: print('   %-8s %s'%(k,json.dumps(f,ensure_ascii=False)[:260]))
