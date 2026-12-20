# -*- coding: utf-8 -*-
import json,io,sys
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(io.open('record/events.json',encoding='utf-8'))
evs=d if isinstance(d,list) else d.get('events',d)
for e in evs:
    if e.get('id') in ('E0101','E0102'):
        print(json.dumps(e,ensure_ascii=False,indent=2)[:1800]); print('---')
