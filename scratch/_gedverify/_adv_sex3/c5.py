import json,re,collections
R="record/"
P=json.load(open(R+"persons_joined.json",encoding="utf-8"))
E=json.load(open(R+"events.json",encoding="utf-8"))
L=open(R+"hunter-knotts.ged",encoding="utf-8").read().split("\n")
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
def parity(p):
    if p.get("living"): return None
    if p["ahn"] and p["ahn"][0]>1: return "M" if p["ahn"][0]%2==0 else "F"
    if p["ahn"]==[1]: return "M"
    return None
a=b=c=d=0; brk=[]
for p in P:
    gs=[l[6:] for l in recs.get(p["id"],[]) if l.startswith("1 SEX ")]
    gs=gs[0] if gs else None
    if gs in (None,"U"): continue
    isp = parity(p) is not None
    hasrole = bool(role.get(p["id"]))
    if isp and hasrole: a+=1
    elif isp and not hasrole: b+=1; brk.append(("parity,NOrole",p["id"]))
    elif not isp and hasrole: c+=1; brk.append(("nonparity,HASrole",p["id"]))
    else: d+=1
print("BICONDITIONAL TEST over the 146 M/F persons:")
print(f"  parity & has HUSB/WIFE role : {a}")
print(f"  parity & no role            : {b}")
print(f"  non-parity & has role       : {c}")
print(f"  non-parity & no role        : {d}")
print("  exceptions:",brk)
# also: do any of the 17 SEX-less persons hold a HUSB/WIFE role?
nos=[p["id"] for p in P if not any(l.startswith("1 SEX") for l in recs.get(p["id"],[]))]
print("SEX-less persons:",len(nos),"of whom hold a HUSB/WIFE role:",[(i,sorted(role[i])) for i in nos if role.get(i)])
