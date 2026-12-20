# -*- coding: utf-8 -*-
import json,re,io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ged=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
cur=nm=None; recs=[]
for i,L in enumerate(ged):
    if L.startswith('0 @') and L.endswith(' INDI'): cur=L.split('@')[1]; nm=None
    elif L.startswith('1 NAME '): nm=L[7:]
    elif L.startswith('1 SEX ') and cur: recs.append((cur,nm,L[6:],i+1))
FEM=('Anna','Maria','Margaretha','Kunigunda','Dorothea','Agnes','Katharina','Barbara','Elisabeth','Eva','Magdalena','Martha','Mary','Sarah','Anne')
print("SECTION G - ged records whose given name is unambiguously feminine but SEX=M:")
bad=[r for r in recs if r[2]=='M' and r[1] and r[1].split()[0] in FEM]
for r in bad: print("   ged line %d  @%s@  %-34s SEX=%s"%(r[3],r[0],r[1],r[2]))
print("   count:",len(bad))
print()
p=[x for x in json.load(open('record/persons_joined.json',encoding='utf-8')) if x['id']=='P0130'][0]
print("SECTION H - record/persons_joined.json P0130:")
print("   name=%r  ahn=%r  father_id=%r  mother_id=%r"%(p.get('name'),p.get('ahn'),p.get('father_id'),p.get('mother_id')))
print("   notes[0]=%r"%((p.get('notes') or [''])[0][:400]))
