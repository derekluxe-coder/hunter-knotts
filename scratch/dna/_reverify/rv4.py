import json, collections
B='C:/users/derek/hunter-knotts/dna/gedmatch/'
nv=json.load(open(B+'NEW_vs_FTDNA_20260919.json',encoding='utf-8'))
print(type(nv), len(nv))
print(json.dumps(nv[0], indent=1)[:900])
