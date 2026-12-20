import json, re, sys, collections, hashlib
R="record"
ged_path = sys.argv[1]
raw = open(ged_path,encoding="utf-8").read()
print("GED:", ged_path, "md5", hashlib.md5(raw.encode()).hexdigest(), "lines", raw.count("\n"))
L = raw.split("\n")

persons=json.load(open(f"{R}/persons.json",encoding="utf-8"))
pj=json.load(open(f"{R}/persons_joined.json",encoding="utf-8"))
events=json.load(open(f"{R}/events.json",encoding="utf-8"))
sources=json.load(open(f"{R}/sources.json",encoding="utf-8"))
print("counts persons/pj/events/sources:",len(persons),len(pj),len(events),len(sources))

# ---- SOUR records in ged and their xrefs
sour_xrefs=[m.group(1) for m in (re.match(r"^0 (@S\d+@) SOUR$",l) for l in L) if m]
cited=[l.split()[2] for l in L if l.startswith("2 SOUR @")]
print("0-level SOUR records :",len(sour_xrefs))
print('"2 SOUR" citation lines:',len(cited))
print("distinct xrefs cited   :",len(set(cited)))
print("ORPHAN SOUR records    :",len(set(sour_xrefs)-set(cited)))

# ---- source-reference instances in events.json
inst=0; bykind=collections.Counter(); refs=set()
for e in events:
    s=e.get("source_ids") or []
    inst+=len(s); refs.update(s)
    if s: bykind[e["type"]]+=len(s)
print("source-ref INSTANCES on events (all types):",inst)
print("distinct src ids referenced on events     :",len(refs))
# also person-level source_ids
pref=set()
for p in persons: pref.update(p.get("source_ids") or [])
allref = refs|pref
print("distinct src ids referenced anywhere      :",len(allref))
srcids={s["id"] for s in sources}
print("referenced but ABSENT from sources.json   :",sorted(allref-srcids))

EM={"birth","death","burial"}
print("instances on birth/death/burial events    :",sum(v for k,v in bykind.items() if k in EM))
print("instances on types build.py never emits   :",sum(v for k,v in bykind.items() if k not in EM))
print("top non-emitted types:")
for k,v in bykind.most_common():
    if k not in EM: print("   %-18s %d"%(k,v))
