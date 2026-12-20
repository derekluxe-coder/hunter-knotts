import json, re
E=json.load(open("record/events.json",encoding="utf-8"))
S=json.load(open("record/sources.json",encoding="utf-8"))
if isinstance(S,dict): S=S.get("sources",S)
ged=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().split("\n")
srcmap={s["id"]:f"@S{i+1}@" for i,s in enumerate(S)}
rev={v:k for k,v in srcmap.items()}
cited=set()
for l in ged:
    m=re.match(r"^2 SOUR (@S\d+@)$", l)
    if m: cited.add(m.group(1))
print("level-2 SOUR citation lines:", sum(1 for l in ged if re.match(r"^2 SOUR @S",l)))
print("distinct sources cited from an INDI fact:", len(cited), "of 299 SOUR records")
allp=sorted(set(s for e in E if e.get("type") in ("parentage","marriage") for s in (e.get("source_ids") or [])))
ov=[d for d in allp if srcmap.get(d) in cited]
print("parentage/marriage docs (union %d) ALSO cited from an INDI fact: %d"%(len(allp),len(ov)))
print("   -> reachable only as an uncited level-0 SOUR record:", len(allp)-len(ov))
# how many FAMs would even get a citation
fam_no_src=[d for d in allp if srcmap.get(d) not in cited]
print("\nsample docs present but never cited from any INDI:")
for d in fam_no_src[:5]:
    i=[k for k,l in enumerate(ged,1) if l=="0 %s SOUR"%srcmap[d]][0]
    print("  ",d,"->",srcmap[d],"line",i,"|",ged[i][:80])
