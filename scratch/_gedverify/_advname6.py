# -*- coding: utf-8 -*-
import io, json, re, collections
G="record/hunter-knotts.ged"
lines=io.open(G,encoding="utf-8-sig").read().split("\n")
persons=json.load(io.open("record/persons.json",encoding="utf-8"))
pj=json.load(io.open("record/persons_joined.json",encoding="utf-8"))
def idx(lst):
    d={}
    for p in lst:
        i=p.get("id") or p.get("person_id")
        if i: d[i]=p
    return d
P,PJ=idx(persons),idx(pj)

cur=None; rows=[]
for n,l in enumerate(lines,1):
    m=re.match(r"^0 @(\w+)@ INDI\s*$",l)
    if m: cur=m.group(1); continue
    if l.startswith("0 "): cur=None
    if cur and l.startswith("1 NAME "):
        rows.append((n,cur,l[7:]))
print("INDI NAME rows:",len(rows))

# extract surname exactly as an importer would: text between first and second '/'
def surname(v):
    a=v.find("/")
    if a<0: return None
    b=v.find("/",a+1)
    return v[a+1:b] if b>=0 else None

sus=[]
for n,pid,v in rows:
    s=surname(v)
    if s is None: sus.append((n,pid,v,s,"NO SLASH")); continue
    bad=[]
    if re.search(r"[0-9]",s): bad.append("digits")
    if re.search(r"[()\[\]?]",s): bad.append("punct")
    if s!=s.strip(): bad.append("padding")
    j=(P.get(pid) or PJ.get(pid) or {}).get("name","")
    if "," in j or " of " in j or "(" in j: bad.append("phrase")
    if bad: sus.append((n,pid,v,s,",".join(sorted(set(bad))),j))
print("\nsuspicious (%d):"%len(sus))
for r in sus: print("  line %d %s ged=%r surname=%r [%s] json=%r"%(r[0],r[1],r[2],r[3],r[4],r[5] if len(r)>5 else ""))
