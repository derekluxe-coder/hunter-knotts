import json, collections
B='C:/users/derek/hunter-knotts/dna/gedmatch/'
tri=json.load(open(B+'triangulation_20260919.json',encoding='utf-8'))
data=[r for r in tri['rows'] if len(r)==11]
pairs=set(); kits=set(); chrs=set(); cms=[]
for r in data:
    chrs.add(r[0]); kits.add(r[1]); kits.add(r[4])
    pairs.add(tuple(sorted((r[1],r[4]))))
    cms.append(float(r[9]))
print("distinct A-B pairs:",len(pairs),"kits:",len(kits))
print("chromosomes:",sorted(chrs),"cM range:",min(cms),max(cms))

# pool
nv=json.load(open(B+'NEW_vs_FTDNA_20260919.json',encoding='utf-8'))
print("NEW_vs_FTDNA keys:", list(nv)[:15] if isinstance(nv,dict) else len(nv))
