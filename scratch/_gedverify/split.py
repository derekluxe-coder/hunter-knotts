import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
pairs=collections.OrderedDict()
for p in P:
    f,m=p.get('father_id'),p.get('mother_id')
    if not (f or m): continue
    pairs.setdefault((f,m),[]).append(p['id'])
fid={}
for i,k in enumerate(pairs): fid[k]=f"F{i+1:04d}"
def nm(i): return byid[i]['name'] if i in byid else f'<<{i} NOT IN DB>>'

print("=== partial-parent families (one side None) ===")
part=[k for k in pairs if not k[0] or not k[1]]
for k in part:
    print(f"  {fid[k]} husb={k[0]} wife={k[1]}  kids={pairs[k]}")
print('count',len(part))

print("\n=== SPLIT COUPLES: same father with None and with a mother ===")
byf=collections.defaultdict(list); bym=collections.defaultdict(list)
for k in pairs:
    if k[0]: byf[k[0]].append(k)
    if k[1]: bym[k[1]].append(k)
n=0
for f,ks in byf.items():
    if len(ks)>1:
        n+=1
        print(f"  father {f} {nm(f)} appears in {len(ks)} families:")
        for k in ks: print(f"     {fid[k]} wife={k[1]} ({nm(k[1]) if k[1] else '-'}) kids={[ (c,nm(c)) for c in pairs[k]]}")
for m,ks in bym.items():
    if len(ks)>1:
        n+=1
        print(f"  mother {m} {nm(m)} appears in {len(ks)} families:")
        for k in ks: print(f"     {fid[k]} husb={k[0]} ({nm(k[0]) if k[0] else '-'}) kids={[(c,nm(c)) for c in pairs[k]]}")
print('multi-family parents:',n)
