import json,re,html,collections
raw=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().split("\n")
cur=None;titl={};fileof={};ln={}
for i,l in enumerate(raw,1):
    m=re.match(r"^0 (@S\d+@) SOUR$",l)
    if m: cur=m.group(1);continue
    if l.startswith("0 "): cur=None;continue
    if cur and l.startswith("1 TITL "): titl[cur]=l[7:];ln[cur]=i
    if cur and l.startswith("2 FILE "): fileof[cur]=l[7:]
src=json.load(open("record/sources.json",encoding="utf-8"))
srcmap={s["id"]:f"@S{i+1}@" for i,s in enumerate(src)}
def emit(cap,unesc):
    t=re.sub(r"[\r\n\t]+"," ",cap).strip()
    if unesc: t=html.unescape(t)
    o=t
    if len(t)>200: t=t[:200].rsplit(" ",1)[0]+"…"
    return o,t
for unesc in (False,True):
    ok=bad=0
    for s_ in src:
        p=srcmap[s_["id"]]
        if p not in titl: continue
        o,t=emit(s_.get("caption") or s_["id"],unesc)
        if t==titl[p]: ok+=1
        else: bad+=1
    print("unescape=%s  reproduced=%d  mismatched=%d"%(unesc,ok,bad))
# with unescape, recompute the numbers over ONLY the 299 emitted records
disc=0;n=0;longest=0;cut_at=[]
for s_ in src:
    p=srcmap[s_["id"]]
    if p not in titl: continue
    o,t=emit(s_.get("caption") or s_["id"],True)
    longest=max(longest,len(o))
    if t.endswith("…") and len(o)>200:
        n+=1; disc+=len(o)-(len(t)-1); cut_at.append(len(t)-1)
print("emitted records            :",len(titl))
print("truncated (ends U+2026)    :",sum(1 for t in titl.values() if t.endswith('…')))
print("captions >200 (unescaped)  :",n)
print("chars discarded            :",disc,"mean %.1f"%(disc/n))
print("longest original caption   :",longest)
print("max TITL value len         :",max(len(t) for t in titl.values()))
