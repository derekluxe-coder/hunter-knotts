# -*- coding: utf-8 -*-
import io,re,unicodedata
lines=io.open("record/hunter-knotts.ged",encoding="utf-8-sig").read().split("\n")
cur=None;rows=[]
for n,l in enumerate(lines,1):
    m=re.match(r"^0 @(\w+)@ INDI\s*$",l)
    if m: cur=m.group(1); continue
    if l.startswith("0 "): cur=None
    if cur and l.startswith("1 NAME "): rows.append((n,cur,l[7:]))
def texts(v):
    # split NAME_PERSONAL into its NAME_TEXT parts per the 5.5.1 grammar
    parts=v.split("/")
    if len(parts)>3: return None,parts          # no grammar alternative has >2 slashes
    return [p for p in parts if p.strip()],parts
BAD=re.compile(r"[,0-9]")
def specialchars(t):
    out=[]
    for ch in t:
        if ch.isalpha() or ch in " .-'" : continue
        if unicodedata.combining(ch): continue
        out.append(ch)
    return out
viol_comma=[];viol_num=[];viol_spec=[];viol_gram=[]
for n,pid,v in rows:
    ts,parts=texts(v)
    if ts is None: viol_gram.append((n,pid,v)); continue
    for t in ts:
        if "," in t: viol_comma.append((n,pid,v)); break
    for t in ts:
        if re.search(r"[0-9]",t): viol_num.append((n,pid,v)); break
    sc=set()
    for t in ts: sc.update(specialchars(t))
    if sc: viol_spec.append((n,pid,v,"".join(sorted(sc))))
def show(name,lst):
    print("\n%s: %d"%(name,len(lst)))
    for r in lst: print("   line %d %s  %r %s"%(r[0],r[1],r[2],r[3] if len(r)>3 else ""))
print("INDI NAME rows:",len(rows))
show("NAME_PERSONAL grammar (>2 slashes)",viol_gram)
show("NAME_TEXT contains a COMMA (spec: excluded)",viol_comma)
show("NAME_TEXT contains a NUMBER (spec: excluded)",viol_num)
show("NAME_TEXT contains special chars not diacritics",viol_spec)
allv=set(r[0] for r in viol_gram+viol_comma+viol_num+viol_spec)
print("\nDISTINCT NAME lines violating the NAME_TEXT/NAME_PERSONAL primitives: %d of %d"%(len(allv),len(rows)))
