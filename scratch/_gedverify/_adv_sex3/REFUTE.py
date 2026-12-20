import json,re,collections,hashlib
R="record/"
b=open(R+"hunter-knotts.ged","rb").read(); L=b.decode("utf-8").split("\n")
print("md5",hashlib.md5(b).hexdigest(),"lines",len(L)-1,"bytes",len(b))
P=json.load(open(R+"persons_joined.json",encoding="utf-8"))
E=json.load(open(R+"events.json",encoding="utf-8"))
recs=collections.defaultdict(list); cur=None
for l in L:
    if l.startswith("0 @"): cur=l.split("@")[1]
    elif cur: recs[cur].append(l)
role=collections.defaultdict(set)
for k,v in recs.items():
    if k.startswith("F"):
        for l in v:
            m=re.match(r"1 (HUSB|WIFE) @([^@]+)@",l)
            if m: role[m.group(2)].add(m.group(1))
sx={k:[l[6:] for l in v if l.startswith("1 SEX ")] for k,v in recs.items()}
sx={k:v[0] for k,v in sx.items() if v}
print("[A] '1 SEX' lines:",len(sx),collections.Counter(sx.values()),
      "| with any level-2 child:",sum(1 for i,l in enumerate(L) if l.startswith("1 SEX") and i+1<len(L) and L[i+1].startswith("2 ")))
par=lambda p:None if p.get("living") else ("M" if p["ahn"][0]%2==0 else "F") if (p["ahn"] and p["ahn"][0]>1) else ("M" if p["ahn"]==[1] else None)
t=collections.Counter()
for p in P:
    if sx.get(p["id"]) in (None,"U"): continue
    t[("parity" if par(p) else "documentary", "role" if role.get(p["id"]) else "no-role")]+=1
print("[B] discriminator test over the 146 M/F persons:",dict(t))
print("[C] level-1 tags bare vs cited:",{tag:(sum(1 for k,v in recs.items() for i,l in enumerate(v) if l.startswith("1 "+tag) and not(i+1<len(v) and v[i+1].startswith("2 "))),
      sum(1 for k,v in recs.items() for i,l in enumerate(v) if l.startswith("1 "+tag) and (i+1<len(v) and v[i+1].startswith("2 "))))
      for tag in ("SEX","NAME","FAMC","FAMS","HUSB","WIFE","CHIL","BIRT","DEAT","BURI")})
i=L.index("0 @P0130@ INDI"); print("[D] ged lines",i+1,"-",i+3,":",L[i:i+3])
