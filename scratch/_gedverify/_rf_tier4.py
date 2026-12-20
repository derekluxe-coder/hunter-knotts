import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
persons=json.load(open('record/persons_joined.json',encoding='utf-8'))
events =json.load(open('record/events.json',encoding='utf-8'))

# --- claim 1: is _given always the SURNAME?
def ged_name(n):
    t=(n or "").split()
    return f"{' '.join(t[:-1])} /{t[-1]}/" if len(t)>1 else f"/{n}/"
multi=surn=single=0
exceptions=[]
for p in persons:
    n=p["name"]
    g=n.split(",")[0].split()[-1] if n else ""
    gn=ged_name(n)
    surn=re.search(r"/(.*)/",gn).group(1)
    if len(n.split())>1:
        multi+=1
        if g!=surn: exceptions.append((p["id"],n,g,surn))
    else:
        single+=1
print("CLAIM1: persons total",len(persons),"| multi-token names",multi,"| single-token",single)
print("CLAIM1: multi-token where _given != GEDCOM SURN:",len(exceptions), exceptions[:5])

# --- replicate tiers exactly as build.py 306-338
results=[]
for p in persons:
    if p.get("living"):
        results.append((p["id"],p["name"],"U","LIVING",None)); continue
    _sex=None; tier=None; ev=None
    if p["ahn"] and p["ahn"][0]>1:
        _sex="M" if p["ahn"][0]%2==0 else "F"; tier="1-ahn"
    elif p["ahn"]==[1]:
        _sex="M"; tier="1-ahn"
    if _sex is None:
        for _e in events:
            if _e.get("type")!="parentage": continue
            _pr=_e.get("parents") or []
            if len(_pr)==2:
                if _pr[0]==p["name"]: _sex="M"; tier="2-parentage"; ev=_e["event_id"]; break
                if _pr[1]==p["name"]: _sex="F"; tier="2-parentage"; ev=_e["event_id"]; break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]):
        _sex="F"; tier="3-nee"
    reached4=False
    if _sex is None:
        reached4=True
        _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
        for _e in events:
            _q=_e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I):
                _sex="M"; tier="4-latin"; ev=_e["event_id"]; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) \
               or re.search(_given+r"in\b",_q):
                _sex="F"; tier="4-latin"; ev=_e["event_id"]; break
    results.append((p["id"],p["name"],_sex,tier,ev,reached4))

t4=[r for r in results if r[3]=="4-latin"]
r4=[r for r in results if len(r)>5 and r[5]]
print()
print("CLAIM: individuals that REACHED tier 4 (fired or abstained):",len(r4))
multi_r4=sum(1 for r in r4 if len(r[1].split())>1)
print("   ...of which _given was the SURNAME (multi-token name):",multi_r4)
print("   ...of which single-token name (true given name):",len(r4)-multi_r4)
print("CLAIM: tier-4 SEX lines emitted:",len(t4))
for r in t4: print("   ",r[0],r[2],"<-",r[4],"|",r[1])
json.dump([list(r) for r in results],open('scratch/_gedverify/_rf_tiers.json','w',encoding='utf-8'),ensure_ascii=False)
