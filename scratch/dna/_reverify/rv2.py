import json, collections
B='C:/users/derek/hunter-knotts/dna/gedmatch/'
tri=json.load(open(B+'triangulation_20260919.json',encoding='utf-8'))
rows=tri['rows']
data=[r for r in rows if len(r)==11]
print("11-col rows:",len(data))
print("sample:",data[0])
print("sample2:",data[1])
