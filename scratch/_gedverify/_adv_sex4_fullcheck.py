import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
persons=json.load(open("record/persons_joined.json",encoding="utf-8"))
events=json.load(open("record/events.json",encoding="utf-8"))
L=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
# actual SEX per INDI from the bytes
actual={}
cur=None
for ln in L:
    if ln.startswith("0 @") and ln.endswith(" INDI"): cur=ln[3:ln.index("@",3)]
    elif ln.startswith("1 SEX ") and cur: actual[cur]=ln[6:]
MW=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
FW=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"
def predict(p,use_in=True):
    if p.get("living"): return "U","living"
    s=None
    if p["ahn"] and p["ahn"][0]>1: s="M" if p["ahn"][0]%2==0 else "F"
    elif p["ahn"]==[1]: s="M"
    if s: return s,"ahn"
    for e in events:
        if e.get("type")!="parentage": continue
        pr=e.get("parents") or []
        if len(pr)==2:
            if pr[0]==p["name"]: return "M","parentage"
            if pr[1]==p["name"]: return "F","parentage"
    if "née" in p["name"] or "nee " in p["name"]: return "F","nee"
    g=p["name"].split(",")[0].split()[-1] if p["name"] else ""
    for e in events:
        q=e.get("quote") or ""
        if g and g not in q: continue
        seg=q[max(0,q.find(g)-70): q.find(g)+40]
        if re.search(MW,seg,re.I): return "M","tier4-Mword"
        if re.search(FW,seg,re.I): return "F","tier4-Fword"
        if use_in and re.search(g+r"in\b",q): return "F","tier4-IN"
    return None,None
mis=0; t4=0; inn=0; diff=0
for p in persons:
    a=actual.get(p["id"])
    pr,why=predict(p,True); pr2,_=predict(p,False)
    if (pr or None)!=(a or None):
        mis+=1; print("MISMATCH",p["id"],p["name"],"pred",pr,"file",a)
    if why and why.startswith("tier4"): t4+=1
    if why=="tier4-IN": inn+=1
    if pr!=pr2: diff+=1
print("persons:",len(persons),"SEX lines in file:",len(actual))
print("model-vs-file mismatches:",mis)
print("tier-4 decisions:",t4,"  of which by -in regex:",inn)
print("persons whose SEX would change if the -in clause were deleted:",diff)
