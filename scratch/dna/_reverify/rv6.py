import json
B='C:/users/derek/hunter-knotts/dna/gedmatch/'
nv=json.load(open(B+'NEW_vs_FTDNA_20260919.json',encoding='utf-8'))
for i in (53,1454):
    r=nv[i]; print(i, "id_family=",r['id_family'],"id_ged=",repr(r['id_ged']),"WikiTreeID=",r['WikiTreeID'],"shared_cm",r['shared_cm'])
for f in ('TREE_6214816_20260920.json','TREE_8014119_20260920.json'):
    t=json.load(open(B+f,encoding='utf-8'))
    print(f,"ged=",t['ged'],"total=",t['individuals_total'],"named=",t['individuals_named'],"hidden=",t['individuals_living_hidden'])
# emails in TREE files?
import re
for f in ('TREE_6214816_20260920.json','TREE_8014119_20260920.json'):
    txt=open(B+f,encoding='utf-8').read()
    print(f,"email-regex hits:",len(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',txt)))
# tri emails masked in onetomany?
tri=json.load(open(B+'triangulation_20260919.json',encoding='utf-8'))
data=[r for r in tri['rows'] if len(r)==11]
tem={r[3] for r in data}|{r[6] for r in data}
print("distinct tri emails:",len(tem), "any masked?", sum(1 for e in tem if '*' in e))
o=json.load(open(B+'onetomany_20260919.json',encoding='utf-8'))
ovals={str(r.get('email','')) for r in o['data']}
print("tri emails byte-identical to an onetomany value:", len(tem & ovals))
print("onetomany email sample:", list(ovals)[:3])
