# -*- coding: utf-8 -*-
import json,sys
pj = json.load(open(sys.argv[1], encoding='utf-8'))
rows = pj if isinstance(pj,list) else pj.get('persons', pj)
idx = {}
for r in rows:
    idx[r.get('id') or r.get('pid')] = r
for t in ['P0128','P0129','P0105','P0130','P0132']:
    r = idx.get(t)
    if r is None:
        print(t,"ABSENT"); continue
    print("%s name=%r role=%r sex=%r keys=%s" % (t, r.get('name'), r.get('role'), r.get('sex'), sorted(r.keys())))
