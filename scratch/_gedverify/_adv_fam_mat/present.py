import json, re
E=json.load(open("record/events.json",encoding="utf-8"))
S=json.load(open("record/sources.json",encoding="utf-8"))
if isinstance(S,dict): S=S.get("sources",S)
ged=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().split("\n")
# map source id -> @Sn@ exactly as build.py does (order of sources.json)
srcmap={s["id"]:f"@S{i+1}@" for i,s in enumerate(S)}
lvl0={}
for i,l in enumerate(ged,1):
    m=re.match(r"^0 (@S\d+@) SOUR$", l)
    if m: lvl0[m.group(1)]=i
print("level-0 SOUR records in file:", len(lvl0))
for t in ("parentage","marriage"):
    docs=sorted(set(s for e in E if e.get("type")==t for s in (e.get("source_ids") or [])))
    inmap=[d for d in docs if d in srcmap]
    present=[d for d in docs if d in srcmap and srcmap[d] in lvl0]
    missing=[d for d in docs if d not in srcmap or srcmap.get(d) not in lvl0]
    print(f"\n{t}: {len(docs)} distinct docs -> present as level-0 SOUR record: {len(present)} ; absent from file: {len(missing)}")
    if missing: print("   MISSING:", missing[:10])
    for d in docs[:3]:
        ln=lvl0[srcmap[d]]
        print(f"   e.g. {d} -> {srcmap[d]} at line {ln}: {ged[ln-1]} | {ged[ln][:90]}")
allp=sorted(set(s for e in E if e.get("type") in ("parentage","marriage") for s in (e.get("source_ids") or [])))
print("\nUNION parentage+marriage distinct docs:", len(allp),
      "present in file:", sum(1 for d in allp if srcmap.get(d) in lvl0))
