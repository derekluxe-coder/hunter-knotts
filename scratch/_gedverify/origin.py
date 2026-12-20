# -*- coding: utf-8 -*-
import json,io,sys,re
sys.stdout.reconfigure(encoding='utf-8')
ps=json.load(io.open('record/persons.json',encoding='utf-8'))
NAME='Joannes Brünner, shepherd of Humprechtshausen'
idx=[i for i,p in enumerate(ps) if p.get('name')==NAME]
print("persons.json indices with that exact name:",idx)
for i in idx:
    print("  idx",i,"has 'id' key?",'id' in ps[i],"ahn",ps[i]['ahn'])
evs=json.load(io.open('record/events.json',encoding='utf-8'))
subj=[e['event_id'] for e in evs if e.get('person_name')==NAME]
print("events whose SUBJECT person_name == that name:",subj)
par=[(e['event_id'],e.get('parents')) for e in evs if NAME in json.dumps(e.get('parents') or [],ensure_ascii=False)]
print("events listing that name among 'parents':",par)
