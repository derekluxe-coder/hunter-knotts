import json, re, sys
M = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
def g_date(d, prec):
    if not d: return None
    if prec == "range" and "/" in d:
        a, b = d.split("/"); return f"BET {a} AND {b}"
    parts = d.split("-")
    if prec == "day" and len(parts) == 3:  return f"{int(parts[2])} {M[int(parts[1])-1]} {parts[0]}"
    if prec == "month" and len(parts) >= 2: return f"{M[int(parts[1])-1]} {parts[0]}"
    return f"ABT {parts[0]}" if prec == "year" else parts[0]

persons = json.load(open('record/persons_joined.json',encoding='utf-8'))
g = open('record/hunter-knotts.ged',encoding='utf-8').read().split("\n")

# parse ged: walk INDI records, collect (pid, tag, date)
cur=None; tag=None; got=[]
for i,l in enumerate(g,1):
    m=re.match(r"^0 @(P\d+)@ INDI$",l)
    if m: cur=m.group(1); tag=None; continue
    if l.startswith("0 "): cur=None; tag=None; continue
    m=re.match(r"^1 (BIRT|DEAT|BURI)$",l)
    if m and cur: tag=m.group(1); continue
    if l.startswith("1 "): tag=None; continue
    m=re.match(r"^2 DATE (.*)$",l)
    if m:
        if not (cur and tag): print("ORPHAN DATE line",i,l)
        else: got.append((cur,tag,m.group(1),i))

exp=[]
for p in persons:
    for t,k in (("BIRT","birth"),("DEAT","death"),("BURI","burial")):
        f=p.get(k)
        if f:
            d=g_date(f["date"],f["precision"])
            if d: exp.append((p["id"],t,d,f["date"],f["precision"]))

print("expected DATE lines:",len(exp)," emitted DATE lines:",len(got))
gd={(a,b):(c,i) for a,b,c,i in got}
ed={(a,b):(c,rd,pr) for a,b,c,rd,pr in exp}
mis=0
for k in sorted(set(gd)|set(ed)):
    if k not in gd: print("MISSING in ged:",k,ed[k]); mis+=1
    elif k not in ed: print("EXTRA in ged:",k,gd[k]); mis+=1
    elif gd[k][0]!=ed[k][0]: print("DIFF",k,"ged=",gd[k],"exp=",ed[k]); mis+=1
print("mismatches:",mis)
