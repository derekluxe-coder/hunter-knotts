import json, re, collections
R="record"
PJ=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
S=json.load(open(f"{R}/sources.json",encoding="utf-8"))
E=json.load(open(f"{R}/events.json",encoding="utf-8"))
srcids={s["id"] for s in S}
print("sources.json ids:",len(srcids))

# 1. The exact expression the guard protects: fct["sources"] for BIRT/DEAT/BURI
guard_seen=0; guard_would_drop=[]
for p in PJ:
    if p.get("living"): continue
    for key in ("birth","death","burial"):
        fct=p.get(key)
        if fct:
            for sid in fct.get("sources",[]) or []:
                guard_seen+=1
                if sid not in srcids: guard_would_drop.append((p["id"],key,sid))
print("citations the emitter iterates over (non-living BIRT/DEAT/BURI):",guard_seen)
print("of those, DROPPED SILENTLY by `if sid in srcmap`:",len(guard_would_drop),guard_would_drop[:5])

# 2. what actually landed in the file
g=open(f"{R}/hunter-knotts.ged",encoding="utf-8").read().splitlines()
print("`2 SOUR @Snn@` lines in the .ged:",sum(1 for l in g if l.startswith("2 SOUR @")))
print("`0 @Snn@ SOUR` records in the .ged:",sum(1 for l in g if re.fullmatch(r"0 @S\d+@ SOUR",l)))

# 3. every source id referenced ANYWHERE in the database
ref=collections.Counter()
def walk(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ("sources","source_ids") and isinstance(v,list):
                for x in v:
                    if isinstance(x,str): ref[x]+=1
            else: walk(v)
    elif isinstance(o,list):
        for x in o: walk(x)
walk(PJ); walk(E)
print("distinct source ids referenced anywhere (persons_joined+events):",len(ref))
print("referenced but ABSENT from sources.json (guard fires):",sorted(set(ref)-srcids))
