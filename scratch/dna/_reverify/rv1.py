import json, collections, re
B='C:/users/derek/hunter-knotts/dna/gedmatch/'
tri=json.load(open(B+'triangulation_20260919.json',encoding='utf-8'))
print("tri keys:", list(tri))
for k,v in tri.items():
    if isinstance(v,list):
        print(" list",k,len(v), v[0] if v else None)
    elif isinstance(v,(str,int,float)):
        print(" scalar",k,repr(v)[:120])
