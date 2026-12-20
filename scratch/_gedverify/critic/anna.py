import json
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
ev={e['event_id']:e for e in json.load(open('record/events.json',encoding='utf-8'))}
for pid in ('P0130','P0157'):
    p=pj[pid]
    print('='*90)
    print(pid,repr(p['name']),'ahn',p.get('ahn'),'living',p.get('living'))
    for k in ('role','life_string','father_id','mother_id','confidence'):
        if p.get(k): print('   %-12s %s'%(k,str(p[k])[:200]))
    for n in (p.get('notes') or [])[:4]:
        print('   NOTE:',str(n)[:400].replace('\n',' '))
    print('   events:',p.get('events'))
    for eid in (p.get('events') or []):
        e=ev.get(eid)
        if e: print('     %s %-12s %s | %s'%(eid,e.get('type'),e.get('date'),str(e.get('quote'))[:180].replace('\n',' ')))
