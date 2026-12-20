import json, re, collections, sys, hashlib
R="record"
ged_path = sys.argv[1] if len(sys.argv)>1 else "record/hunter-knotts.ged"
G=open(ged_path,encoding="utf-8").read().split("\n")
print("GED:",ged_path,"md5",hashlib.md5(open(ged_path,'rb').read()).hexdigest(),"lines",len([l for l in G if l]))
ev=json.load(open(f"{R}/events.json",encoding="utf-8"))
if isinstance(ev,dict): ev=ev.get("events",ev)
src=json.load(open(f"{R}/sources.json",encoding="utf-8"))
if isinstance(src,dict): src=src.get("sources",src)
pj=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
print("events",len(ev),"sources",len(src),"persons_joined",len(pj))

# 1. source-reference instances on events, all types
inst=0; bykind=collections.Counter(); refids=set()
for e in ev:
    sids=e.get("source_ids") or []
    inst+=len(sids); bykind[e.get("type")]+=len(sids); refids|=set(sids)
print("A. source-ref INSTANCES on events (all types):",inst)
print("A. distinct event types carrying >=1 ref:",len([k for k,v in bykind.items() if v]))
print("A. distinct source ids referenced by events:",len(refids))

# person-level source_ids too
prefs=set()
pers=json.load(open(f"{R}/persons.json",encoding="utf-8"))
if isinstance(pers,dict): pers=pers.get("persons",pers)
for p in pers: prefs|=set(p.get("source_ids") or [])
print("A. distinct ids referenced by persons.json:",len(prefs))
allref = refids|prefs
print("A. distinct ids referenced ANYWHERE (events+persons):",len(allref))

srcids={s["id"] for s in src}
print("B. referenced but ABSENT from sources.json (the `if sid in srcmap` guard):",sorted(allref-srcids))

# 2. what reaches the ged
lvl2=[l for l in G if l.startswith("2 SOUR ")]
print("C. '2 SOUR' lines in ged:",len(lvl2))
cited_ptr=set(l.split()[2] for l in lvl2)
print("C. distinct @S..@ pointers cited:",len(cited_ptr))

# map pointers back to source ids the way build.py does
srcmap={}; sn=1
for s_ in src: srcmap[s_["id"]]=f"@S{sn}@"; sn+=1
rev={v:k for k,v in srcmap.items()}
cited_ids={rev[p] for p in cited_ptr if p in rev}
print("C. distinct DOCUMENTS cited in ged:",len(cited_ids))
print("D. referenced documents NEVER cited:",len(allref-cited_ids))

# 3. orphan SOUR records
rec0=[l for l in G if re.match(r"^0 @S\d+@ SOUR$",l)]
print("E. SOUR records emitted:",len(rec0))
allptr={l.split()[1] for l in rec0}
print("E. orphan SOUR records (nothing points at them):",len(allptr-cited_ptr))

# 4. breakdown of lost instances
EMIT={"birth","death","burial"}
lost_never=sum(v for k,v in bykind.items() if k not in EMIT)
on_bdb=sum(v for k,v in bykind.items() if k in EMIT)
print("F. instances on birth/death/burial events:",on_bdb)
print("F. instances on types build.py NEVER emits:",lost_never)
for k,v in bykind.most_common(14):
    if k not in EMIT: print(f"      {k:<18}{v}")
print("F. total emitted-type instances that still didn't reach ged:",on_bdb-len(lvl2))
