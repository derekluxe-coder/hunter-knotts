import re, json, io, sys
p="record/hunter-knotts.ged"
lines=open(p,encoding="utf-8").read().split("\n")
cur=None; recs=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(\w+)@ INDI',l)
    if m: cur=m.group(1)
    if l.startswith("1 NAME "):
        recs.append((i,cur,l[7:]))
print("total 1 NAME lines:",len(recs))
print("distinct INDI with a NAME:",len({r[1] for r in recs}))

# spec grammar check: NAME_PERSONAL 5.5.1
pat=re.compile(r'^([^/]*)(?:/([^/]*)/)?([^/]*)$')
bad_slash=[r for r in recs if r[2].count("/") not in (0,2)]
print("lines whose slash-count is not 0 or 2:",len(bad_slash))

# NAME_TEXT := TEXT excluding commas, numbers, special characters, and slashes
def parts(s):
    m=re.match(r'^(.*?)\s*/(.*?)/\s*(.*)$',s)
    return (m.group(1),m.group(2),m.group(3)) if m else (s,None,"")

comma=[];num=[];paren=[];other=[]
for i,x,s in recs:
    g,su,sfx=parts(s)
    blob=" ".join(v for v in (g,su,sfx) if v)
    if "," in blob: comma.append((i,x,s))
    if re.search(r'\d',blob): num.append((i,x,s))
    if re.search(r'[()]',blob): paren.append((i,x,s))
print("NAME lines containing a comma in NAME_TEXT:",len(comma))
print("NAME lines containing a digit in NAME_TEXT:",len(num))
print("NAME lines containing a parenthesis in NAME_TEXT:",len(paren))
u={r[1] for r in comma}|{r[1] for r in num}|{r[1] for r in paren}
print("union of comma/digit/paren INDI:",len(u))
