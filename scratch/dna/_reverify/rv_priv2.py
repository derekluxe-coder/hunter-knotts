# -*- coding: utf-8 -*-
import json,re,sys,os
sys.path.insert(0,'C:/users/derek/hunter-knotts/tools')
import dna_crosscheck as X
md=open('C:/users/derek/hunter-knotts/dna/gedmatch/NEW_COUSIN_PLACEMENT_20260920.md',encoding='utf-8').read()
cs=X.chart_surnames_of() if hasattr(X,'chart_surnames_of') else None
print("chart_surnames type",type(cs),len(cs) if cs is not None else None)
CS=set()
try:
    for s in cs: CS.add(str(s).lower())
except Exception as e: print("iter err",e)
toks=['bently','black','bybee','carr','casey','duncan','harry','johnson','jones','martha','murphy','norman','ray','rebecca','reynolds','sally','sherry','stanley','stephens','walker','willis','andme','ancestry']
for t in toks:
    inchart = t in CS
    # where does it appear
    lines=[i+1 for i,l in enumerate(md.splitlines()) if re.search(r'\b%s\b'%t,l,re.I)]
    print("%-10s chart_surname=%-5s lines=%s"%(t,inchart,lines[:6]))
