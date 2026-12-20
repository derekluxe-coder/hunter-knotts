import json,re,collections
R="record/"
P=json.load(open(R+"persons_joined.json",encoding="utf-8"))
E=json.load(open(R+"events.json",encoding="utf-8"))
L=open(R+"hunter-knotts.ged",encoding="utf-8").read().split("\n")

# replicate build.py 306-339 tier logic exactly
tier=collections.Counter(); who=collections.defaultdict(list)
sexof={}
for p in P:
    if p.get("living"):
        sexof[p["id"]]="U"; tier["living->U"]+=1; who["living->U"].append(p["id"]); continue
    _sex=None; t=None
    if p["ahn"] and p["ahn"][0]>1: _sex="M" if p["ahn"][0]%2==0 else "F"; t="1-parity"
    elif p["ahn"]==[1]: _sex="M"; t="1-parity(ahn1)"
    if _sex is None:
        for _e in E:
            if _e.get("type")!="parentage": continue
            _pr=_e.get("parents") or []
            if len(_pr)==2:
                if _pr[0]==p["name"]: _sex="M"; t="2-parentage"; break
                if _pr[1]==p["name"]: _sex="F"; t="2-parentage"; break
    if _sex is None and ("née" in p["name"] or "nee " in p["name"]): _sex="F"; t="3-nee"
    if _sex is None:
        _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
        for _e in E:
            _q=_e.get("quote") or ""
            if _given and _given not in _q: continue
            _seg=_q[max(0,_q.find(_given)-70):_q.find(_given)+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I): _sex="M";t="4-register";break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) or re.search(_given+r"in\b",_q): _sex="F";t="4-register";break
    tier[t or "none"]+=1; who[t or "none"].append(p["id"])
    if _sex: sexof[p["id"]]=_sex
print("TIER TALLY:",dict(tier))
print("total emitted SEX:",len(sexof))

# ground truth from the ged
cur=None; gsex={}; fams=collections.defaultdict(list); role={}
recs=collections.defaultdict(list)
for l in L:
    if l.startswith("0 @"): cur=l.split("@")[1]
    elif cur: recs[cur].append(l)
for k,v in recs.items():
    for l in v:
        if l.startswith("1 SEX "): gsex[k]=l[6:]
for k,v in recs.items():
    if not k.startswith("F"): continue
    for l in v:
        m=re.match(r"1 (HUSB|WIFE) @([^@]+)@",l)
        if m: role.setdefault(m.group(2),set()).add(m.group(1))
print("ged SEX tally:",collections.Counter(gsex.values()))
print("recompute == ged ? ", sexof==gsex)
mism={k:(sexof.get(k),gsex.get(k)) for k in set(sexof)|set(gsex) if sexof.get(k)!=gsex.get(k)}
print("mismatches:",mism)

# KEY TEST: is the parity basis RECOVERABLE from the ged alone via HUSB/WIFE?
par=[i for i in who["1-parity"]]+[i for i in who["1-parity(ahn1)"]]
rec=0; norole=[]
for pid in par:
    r=role.get(pid,set())
    want="HUSB" if gsex.get(pid)=="M" else "WIFE"
    if r=={want}: rec+=1
    else: norole.append((pid,gsex.get(pid),sorted(r)))
print(f"parity people: {len(par)}; whose SEX is exactly re-derivable from their HUSB/WIFE role in the ged: {rec}")
print("not re-derivable:",norole)
