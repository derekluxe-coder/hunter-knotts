import re,sys,collections
G=sys.argv[1]
raw=open(G,encoding="utf-8").read().split("\n")
cur=None;titl={};ln={}
for i,l in enumerate(raw,1):
    m=re.match(r"^0 (@S\d+@) SOUR$",l)
    if m: cur=m.group(1);continue
    if l.startswith("0 "): cur=None;continue
    if cur and l.startswith("1 TITL "): titl[cur]=l[7:];ln[cur]=i
d=collections.defaultdict(list)
for s,t in titl.items(): d[t].append(s)
dups={t:v for t,v in d.items() if len(v)>1}
print(G)
print("  SOUR with TITL      :",len(titl))
print("  ending U+2026       :",sum(1 for t in titl.values() if t.endswith("…")))
print("  max TITL value len  :",max(len(t) for t in titl.values()))
print("  colliding TITLs     :",len(dups),"->",[(v,[ln[x] for x in v]) for v in dups.values()])
