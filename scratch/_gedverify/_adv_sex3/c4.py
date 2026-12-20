import json,re,collections
R="record/"
P=json.load(open(R+"persons_joined.json",encoding="utf-8"))
E=json.load(open(R+"events.json",encoding="utf-8"))
L=open(R+"hunter-knotts.ged",encoding="utf-8").read().split("\n")
recs=collections.defaultdict(list); cur=None
for l in L:
    if l.startswith("0 @"): cur=l.split("@")[1]
    elif cur: recs[cur].append(l)
role=collections.defaultdict(set)
for k,v in recs.items():
    if k.startswith("F"):
        for l in v:
            m=re.match(r"1 (HUSB|WIFE) @([^@]+)@",l)
            if m: role[m.group(2)].add(m.group(1))
def tier_of(p):
    if p.get("living"): return "living"
    if p["ahn"] and p["ahn"][0]>1: return "1-parity"
    if p["ahn"]==[1]: return "1-parity"
    for _e in E:
        if _e.get("type")!="parentage": continue
        _pr=_e.get("parents") or []
        if len(_pr)==2:
            if _pr[0]==p["name"] or _pr[1]==p["name"]: return "2-parentage"
    if "née" in p["name"] or "nee " in p["name"]: return "3-nee"
    _given=p["name"].split(",")[0].split()[-1] if p["name"] else ""
    for _e in E:
        _q=_e.get("quote") or ""
        if _given and _given not in _q: continue
        _seg=_q[max(0,_q.find(_given)-70):_q.find(_given)+40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I): return "4-register"
        if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) or re.search(_given+r"in\b",_q): return "4-register"
    return "none"
out=collections.defaultdict(list)
for p in P:
    t=tier_of(p)
    if t in ("none",): continue
    gs=[l[6:] for l in recs.get(p["id"],[]) if l.startswith("1 SEX ")]
    out[t].append((p["id"],gs[0] if gs else None,sorted(role.get(p["id"],[])),p["name"][:48]))
for t in ("2-parentage","3-nee","4-register","living"):
    print("=== ",t,len(out[t]))
    for r in out[t]: print("   ",r)
# how many of the 150 SEX'd persons have >=1 document cited in the ged at all
cited=0
for k,v in recs.items():
    if any(l.startswith("1 SEX") for l in v) and any(l.startswith("2 SOUR") for l in v): cited+=1
print("persons with a SEX line that ALSO carry >=1 '2 SOUR' citation in their INDI record:",cited,"of 150")
# NAME lines: does 'nee' survive?
print("NAME lines containing nee/née:",[l for k,v in recs.items() for l in v if l.startswith("1 NAME") and ("nee" in l.lower() or "née" in l.lower())][:8])
