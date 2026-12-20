# -*- coding: utf-8 -*-
import json,io,sys
sys.stdout.reconfigure(encoding='utf-8')
for f in ['record/persons.json','record/persons_joined.json']:
    d=json.load(io.open(f,encoding='utf-8'))
    ps=d if isinstance(d,list) else d.get('persons',d)
    print("=== ",f,"count",len(ps))
    for p in ps:
        n=p.get('name','')
        if 'Br' in n and ('nner' in n) or 'Kl' in n and 'ffel' in n:
            print("   ",json.dumps(p,ensure_ascii=False)[:400])
