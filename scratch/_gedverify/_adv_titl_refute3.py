import json,re,html
G="scratch/_gedverify/_audited_59bd9eb.ged"
raw=open(G,encoding="utf-8").read().split("\n")
cur=None;titl={};ln={}
for i,l in enumerate(raw,1):
    m=re.match(r"^0 (@S\d+@) SOUR$",l)
    if m: cur=m.group(1);continue
    if l.startswith("0 "): cur=None;continue
    if cur and l.startswith("1 TITL "): titl[cur]=l[7:];ln[cur]=i
src=json.load(open("record/sources.json",encoding="utf-8"))
inv={f"@S{i+1}@":s for i,s in enumerate(src)}
def cap(p): return html.unescape(re.sub(r"[\r\n\t]+"," ",inv[p].get("caption") or "").strip())
print("== CHAR header ==", [l for l in raw[:12] if l.startswith("1 CHAR")])
# ellipsis byte check
b=open(G,"rb").read()
print("U+2026 as UTF-8 e2 80 a6 count:",b.count(b"\xe2\x80\xa6"), "| '...' ascii in TITL lines:",
      sum(1 for t in titl.values() if "..." in t))
print("TITL containing raw '@' :",sum(1 for t in titl.values() if "@" in t))
print("TITL empty              :",sum(1 for t in titl.values() if not t.strip()))
print("TITL with ctrl chars    :",sum(1 for t in titl.values() if any(ord(c)<32 for c in t)))
print()
for p in ("@S272@","@S273@","@S231@","@S232@","@S1@"):
    print(p,"line",ln[p],"| TITL len",len(titl[p]))
    print("   TITL :",titl[p])
    print("   next 70 of original:",repr(cap(p)[len(titl[p])-1:len(titl[p])-1+70]))
    print("   orig len",len(cap(p)))
print()
a,bb=cap("@S272@"),cap("@S273@")
k=0
while k<min(len(a),len(bb)) and a[k]==bb[k]: k+=1
print("S272/S273 identical for",k,"chars; cut value len",len(titl['@S272@']),"(content",len(titl['@S272@'])-1,")")
print("  A[",k-4,":",k+50,"] =",repr(a[k-4:k+50]))
print("  B[",k-4,":",k+50,"] =",repr(bb[k-4:k+50]))
print("  cut lands after:",repr(titl['@S272@'][-60:]))
# label/preposition heuristic
PREP=set("of in on at to for from by with under and the a an as into over per via is are was were".split())
LAB=0;ex=[]
for p,t in titl.items():
    if not t.endswith("…"): continue
    w=t[:-1].rstrip()
    last=re.sub(r"[^A-Za-z]","",w.split()[-1]).lower() if w.split() else ""
    endpunct = w.endswith((":",",",";","-","·","—","("))
    if last in PREP or endpunct:
        LAB+=1; ex.append((p,w[-45:]))
print()
print("truncations ending in a preposition or trailing label punctuation:",LAB)
for p,e in ex[:6]: print("   ",p,repr(e))
