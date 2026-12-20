import json, re, collections
R="C:/users/derek/hunter-knotts/record/"
GED="C:/users/derek/hunter-knotts/scratch/_gedverify/_audited_59bd9eb.ged"
ev=json.load(open(R+"events.json",encoding="utf-8"))
if isinstance(ev,dict): ev=ev.get("events",ev)
src=json.load(open(R+"sources.json",encoding="utf-8"))
if isinstance(src,dict): src=src.get("sources",src)
pj=json.load(open(R+"persons_joined.json",encoding="utf-8"))
ps=json.load(open(R+"persons.json",encoding="utf-8"))
print("events",len(ev),"sources",len(src),"pj",len(pj),"persons",len(ps))

# 1. source-reference instances on events, all types
inst=0; bytype=collections.Counter(); refids=set()
for e in ev:
    sids=e.get("source_ids") or []
    inst+=len(sids)
    bytype[e.get("type")]+=len(sids)
    refids.update(sids)
print("source-ref instances on events:",inst)
print("distinct src ids referenced on events:",len(refids))

# also person-level source_ids in persons.json
prefs=set()
for p in ps:
    prefs.update(p.get("source_ids") or [])
allref=refids|prefs
print("distinct referenced anywhere (events+persons.json):",len(allref))
srcids={s["id"] for s in src}
print("referenced but ABSENT from sources.json:",sorted(allref-srcids))

# 2. GED: count '2 SOUR'
L=open(GED,encoding="utf-8").read().split("\n")
g2=[l for l in L if l.startswith("2 SOUR ")]
print("'2 SOUR' lines in ged:",len(g2))
cited_ptr=set(l.split()[2] for l in g2)
print("distinct @S..@ pointers cited:",len(cited_ptr))
# 0-level SOUR records
s0=[l for l in L if re.match(r"^0 @S\d+@ SOUR$",l)]
print("0-level SOUR records:",len(s0))
allptr=set(l.split()[1] for l in s0)
print("orphan SOUR records (no 2 SOUR points at them):",len(allptr-cited_ptr))

# 3. breakdown of instances by emitted/not
EM={"birth","death","burial"}
on_bdb=sum(v for k,v in bytype.items() if k in EM)
not_em=inst-on_bdb
print("instances on birth/death/burial events:",on_bdb)
print("instances on never-emitted event types:",not_em)
for k,v in bytype.most_common(15):
    print("   ",k,v, "EMITTED" if k in EM else "")
print("total distinct event types:",len(bytype))
