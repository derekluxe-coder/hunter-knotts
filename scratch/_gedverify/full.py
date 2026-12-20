# -*- coding: utf-8 -*-
import json,io,sys
sys.stdout.reconfigure(encoding='utf-8')
ps=json.load(io.open('record/persons.json',encoding='utf-8'))
print("persons.json entries named exactly 'Joannes Brünner, shepherd of Humprechtshausen':")
n=0
for i,p in enumerate(ps):
    if p.get('name')=='Joannes Brünner, shepherd of Humprechtshausen':
        n+=1
        print("  --- index",i,"---")
        print(json.dumps(p,ensure_ascii=False,indent=2))
print("COUNT IN persons.json =",n)
pj=json.load(io.open('record/persons_joined.json',encoding='utf-8'))
print()
print("persons_joined.json same name:")
for p in pj:
    if p.get('name')=='Joannes Brünner, shepherd of Humprechtshausen':
        print("  id=",p.get('id'),"ahn=",p.get('ahn'),"life=",p.get('life_string'))
