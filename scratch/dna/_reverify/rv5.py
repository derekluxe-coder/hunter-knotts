import json, collections
B='C:/users/derek/hunter-knotts/dna/gedmatch/'
nv=json.load(open(B+'NEW_vs_FTDNA_20260919.json',encoding='utf-8'))
tri=json.load(open(B+'triangulation_20260919.json',encoding='utf-8'))
data=[r for r in tri['rows'] if len(r)==11]
kit2idx={}
for i,r in enumerate(nv):
    for k in (r.get('kit_num'), r.get('kit_num_ext')):
        if k: kit2idx.setdefault(k,i)
tk=set()
for r in data: tk.add(r[1]); tk.add(r[4])
inpool=sorted(k for k in tk if k in kit2idx)
print("tri kits in pool:",len(inpool))
idxs=sorted({kit2idx[k] for k in inpool})
print("row indices:", idxs)
print("NEW ids:", ", ".join("NEW-%04d"%i for i in idxs))
pairs={tuple(sorted((r[1],r[4]))) for r in data}
both=[p for p in pairs if p[0] in kit2idx and p[1] in kit2idx]
print("pairs both in pool:",len(both))
# X-certified
xc=[i for i,r in enumerate(nv) if (r.get('x_shared_cm') or 0)>0]
print("X-certified rows:",xc, "tri touches X:", [i for i in xc if i in idxs])

# [3] ambiguity
c=collections.Counter((r['shared_cm'],r['largest']) for r in nv)
print("NEW pool: distinct pairs",len(c),"rows in groups>1",sum(v for v in c.values() if v>1),"groups>1",sum(1 for v in c.values() if v>1))
o=json.load(open(B+'onetomany_20260919.json',encoding='utf-8'))
od=o['data']
print("parent rows:",len(od))
c2=collections.Counter((r['shared_cm'],r['largest']) for r in od)
print("parent: distinct",len(c2),"rows in groups>1",sum(v for v in c2.values() if v>1),"groups>1",sum(1 for v in c2.values() if v>1))

# [6] mt/Y
print("MT H13a1a1:",sum(1 for r in nv if r.get('MT_haplo')=='H13a1a1'))
print("MT H13a1a1a:",sum(1 for r in nv if r.get('MT_haplo')=='H13a1a1a'))
for lab in ('R-M167','SRY2627','R-SRY2627'):
    print("Y",lab,sum(1 for r in nv if r.get('Y_haplo')==lab))
