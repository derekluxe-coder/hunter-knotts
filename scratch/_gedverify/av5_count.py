import re,json
lines=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
cur=None;recs=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(\w+)@ INDI',l)
    if m: cur=m.group(1)
    if l.startswith("1 NAME ") and cur: recs.append((i,cur,l[7:]))
def sur(s):
    m=re.match(r'^(.*?)\s*/(.*?)/\s*(.*)$',s); return (m.group(1),m.group(2)) if m else (s,None)
SUFFIX={"Sr.","Sr","Jr.","Jr","III","II","IV"}
A=set();B=set();NARR=set();ALL={}
for i,x,s in recs:
    g,su=sur(s); ALL[x]=(i,s)
    if su in SUFFIX: A.add(x)                                  # suffix as surname
    if su and re.search(r'[,\d]',g or ""): A.add(x)            # descriptive tail -> village/occupation/number
    if su and re.search(r'[)(]',su): A.add(x)                  # stray paren in surname
    if re.search(r'\bné[e]?\b|\(.*\)',g or ""): B.add(x)       # maiden/parenthetical in given slot
    if re.search(r'—|index is built|did not end at fiche|marriage —',s): NARR.add(x)
print("A (surname slot not a surname):",len(A),sorted(A))
print("B (given slot holds maiden/parenthetical):",len(B),sorted(B))
print("A|B:",len(A|B))
print("A|B minus narrative-title pseudo-persons:",len((A|B)-NARR), sorted((A|B)-NARR))
print("narrative:",sorted(NARR))
print()
print("total INDI:",len({r[1] for r in recs}))
print("pct of 167:", round(100*len((A|B)-NARR)/167,1))
