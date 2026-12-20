# -*- coding: utf-8 -*-
import json, re, io, sys
GED="record/hunter-knotts.ged"
raw=open(GED,"rb").read().decode("utf-8-sig")
lines=raw.split("\n")
# strip trailing \r
lines=[l.rstrip("\r") for l in lines]

# parse INDI blocks
cur=None
names={}   # xref -> list of (lineno, value)
order=[]
for i,l in enumerate(lines, start=1):
    m=re.match(r"^0 @([^@]+)@ INDI\s*$", l)
    if m:
        cur=m.group(1); order.append(cur); names.setdefault(cur,[])
        continue
    if re.match(r"^0 ", l):
        cur=None
    if cur and l.startswith("1 NAME "):
        names[cur].append((i, l[len("1 NAME "):]))

tot=sum(len(v) for v in names.values())
print("INDI records:", len(order), " level-1 NAME rows inside INDI:", tot)

def split_ged(v):
    m=re.match(r"^(.*?)/(.*?)/(.*)$", v)
    if not m: return (v, None, "")
    return (m.group(1), m.group(2), m.group(3))

persons=json.load(open("record/persons.json",encoding="utf-8"))
if isinstance(persons,dict):
    for k in ("persons","people","records"):
        if k in persons: persons=persons[k]; break
pj=json.load(open("record/persons_joined.json",encoding="utf-8"))
if isinstance(pj,dict):
    for k in ("persons","people","records"):
        if k in pj: pj=pj[k]; break
byid={}
for p in list(persons)+list(pj):
    pid=p.get("id") or p.get("pid") or p.get("person_id")
    if pid and pid not in byid: byid[pid]=p
print("persons.json:",len(persons)," persons_joined.json:",len(pj))

# reimplement ged_name
def ged_name(n):
    t=(n or "").split()
    return f"{' '.join(t[:-1])} /{t[-1]}/" if len(t)>1 else f"/{n}/"

sus=[]
allrows=[]
for x in order:
    for (ln,val) in names[x]:
        giv,sur,rest=split_ged(val)
        p=byid.get(x)
        jn=(p or {}).get("name") or (p or {}).get("display_name")
        allrows.append((ln,x,val,giv,sur,jn))
print()
print("=== every emitted NAME with its parsed surname ===")
for ln,x,val,giv,sur,jn in allrows:
    print(f"{ln}\t{x}\tGED={val!r}\tGIVN_field={giv!r}\tSURN_field={sur!r}\tjson={jn!r}")
