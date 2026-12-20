import json, os, re, collections
R="record"
P=json.load(open(f"{R}/persons.json",encoding="utf-8"))
PJ=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
S=json.load(open(f"{R}/sources.json",encoding="utf-8"))
E=json.load(open(f"{R}/events.json",encoding="utf-8"))
def lst(x): return x if isinstance(x,list) else x.get(list(x.keys())[0]) if isinstance(x,dict) else []
for n,o in (("persons",P),("persons_joined",PJ),("sources",S),("events",E)):
    print(n, type(o).__name__, len(o))
