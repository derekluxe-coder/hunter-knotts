import json
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
for pid in ('P0130','P0157','P0105','P0158'):
    p=pj[pid]
    print('='*100)
    print(pid,repr(p['name']),'ahn',p.get('ahn'))
    print('   role:',str(p.get('role'))[:200])
    for n in (p.get('notes') or [])[:3]: print('   NOTE:',str(n)[:350].replace('\n',' '))
    for e in (p.get('events') or []):
        if isinstance(e,dict):
            print('   EV %s %-12s date=%s place=%s'%(e.get('event_id'),e.get('type'),e.get('date'),str(e.get('place'))[:40]))
            print('      parents:',e.get('parents'))
            print('      quote:',str(e.get('quote'))[:230].replace('\n',' '))
