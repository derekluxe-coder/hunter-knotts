import json,re
P=json.load(open('record/persons.json',encoding='utf-8'))
PJ=json.load(open('record/persons_joined.json',encoding='utf-8'))
def idx(o):
    if isinstance(o,dict):
        for k in ('persons','people','records','items'):
            if k in o: return o[k]
        return list(o.values())
    return o
for nm,o in (('persons.json',P),('persons_joined.json',PJ)):
    L=idx(o); print(nm,'len',len(L),'type',type(L[0]).__name__)
    if isinstance(L[0],dict): print('  keys:',sorted(L[0].keys()))
