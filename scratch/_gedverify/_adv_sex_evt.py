# -*- coding: utf-8 -*-
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
E=json.load(open('record/events.json',encoding='utf-8'))
d={e.get('event_id'):(i,e) for i,e in enumerate(E)}
for eid in ('E0044','E0045','E0070','E0077','E0101','E0102'):
    if eid not in d: print(eid,'MISSING'); continue
    i,e=d[eid]
    print('=== idx',i,eid,'type=',e.get('type'))
    for k in ('person_name','person_ahn','person_id','spouse_name','parents','date','place','identity_id','confidence'):
        if e.get(k) is not None: print('   %s = %r'%(k,e[k]))
    print('   quote =',repr(e.get('quote')))
    print()
