# -*- coding: utf-8 -*-
import json,re,sys
md=open('C:/users/derek/hunter-knotts/dna/gedmatch/NEW_COUSIN_PLACEMENT_20260920.md',encoding='utf-8').read()
P=json.load(open('C:/users/derek/hunter-knotts/record/persons.json',encoding='utf-8'))
ppl = P['persons'] if isinstance(P,dict) and 'persons' in P else P
chart=set()
def walk(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('surname','name','given','family') and isinstance(v,str):
                for t in re.findall(r"[A-Za-z]{3,}",v): chart.add(t.lower())
            else: walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(ppl)
toks=['bently','black','bybee','carr','casey','duncan','harry','johnson','jones','martha','murphy','norman','ray','rebecca','reynolds','sally','sherry','stanley','stephens','walker','willis','andme','ancestry','derek','link','son','tag','will','below','family','dna','maternal','haplogroup']
lines=md.splitlines()
for t in toks:
    ln=[i+1 for i,l in enumerate(lines) if re.search(r'\b%s\b'%t,l,re.I)]
    print("%-11s in_record_persons=%-5s md_lines=%s"%(t, t in chart, ln[:5]))
