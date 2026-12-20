import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
persons=json.load(open("record/persons_joined.json",encoding="utf-8"))
events=json.load(open("record/events.json",encoding="utf-8"))
MW=r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b"
FW=r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b"

def tier123(p):
    s=None
    if p["ahn"] and p["ahn"][0]>1: s="M" if p["ahn"][0]%2==0 else "F"
    elif p["ahn"]==[1]: s="M"
    if s is None:
        for e in events:
            if e.get("type")!="parentage": continue
            pr=e.get("parents") or []
            if len(pr)==2:
                if pr[0]==p["name"]: s="M";break
                if pr[1]==p["name"]: s="F";break
    if s is None and ("née" in p["name"] or "nee " in p["name"]): s="F"
    return s

def tier4(p,use_in=True):
    g=p["name"].split(",")[0].split()[-1] if p["name"] else ""
    for i,e in enumerate(events):
        q=e.get("quote") or ""
        if g and g not in q: continue
        seg=q[max(0,q.find(g)-70): q.find(g)+40]
        m=re.search(MW,seg,re.I)
        if m: return "M","M-word '%s'"%m.group(0),e.get("event_id"),i
        f=re.search(FW,seg,re.I)
        if f: return "F","F-word '%s'"%f.group(0),e.get("event_id"),i
        if use_in:
            x=re.search(g+r"in\b",q)
            if x: return "F","-in '%s'"%x.group(0),e.get("event_id"),i
    return None,None,None,None

rows=[]
for p in persons:
    if p.get("living"): continue
    if tier123(p) is not None: continue
    a=tier4(p,True); b=tier4(p,False)
    rows.append((p["id"],p["name"],a,b))
print("=== TIER-4 persons ===")
for pid,name,a,b in rows:
    flag="  <<<DIFFERS" if a[0]!=b[0] else ""
    print(f"{pid} sex={a[0]} via {str(a[1]):26s} {a[2]} idx={a[3]}  | without-in: {b[0]} via {b[1]}{flag}  name={name!r}")
print("tier4 count =",len(rows))
print("decided by -in regex =",sum(1 for r in rows if r[2][1] and r[2][1].startswith("-in")))
print("SEX output changes if -in clause deleted =",sum(1 for r in rows if r[2][0]!=r[3][0]))
