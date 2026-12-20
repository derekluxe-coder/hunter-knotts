import json, re, collections
G="scratch/_gedverify/adv_spec/audited.ged"; PJ="scratch/_gedverify/adv_spec/audited_persons_joined.json"
raw=[l for l in open(G,encoding="utf-8").read().split("\n") if l!=""]
# srcmap: @Sn@ -> FILE id
recs=[];cur=None
for l in raw:
    if l.startswith("0 "):
        cur=[l,[]];recs.append(cur)
    elif cur: cur[1].append(l)
x2file={}
for h,b in recs:
    m=re.match(r"^0 (@S\d+@) SOUR$",h)
    if m:
        f=[q[7:] for q in b if q.startswith("2 FILE ")]
        x2file[m.group(1)]=f[0] if f else None
print("SOUR records emitted in file:",len(x2file))
srcs=json.load(open("record/sources.json",encoding="utf-8"))
print("sources.json entries        :",len(srcs))
# which @S@ xrefs are actually cited anywhere
citedx=set()
for h,b in recs:
    for l in b:
        if l.startswith("2 SOUR @"): citedx.add(l[7:])
print("distinct SOUR xrefs cited   :",len(citedx))
print("ORPHAN SOUR records (0 refs):",len(x2file)-len(citedx))
citedfiles={x2file[x] for x in citedx if x in x2file}
pj=json.load(open(PJ,encoding="utf-8"))
indi={}
for h,b in recs:
    m=re.match(r"^0 @(P\d+)@ INDI$",h)
    if m: indi[m.group(1)]=b
cited={p for p,b in indi.items() if any(l.startswith("2 SOUR ") for l in b)}
sourced={p["id"]:p for p in pj if p.get("source_ids")}
zero=[p for p in sourced if p in indi and p not in cited]
# For the 97: are their documents present as SOUR records, and cited elsewhere?
tot=0; present=0; citedelse=0
for pid in zero:
    for sid in sourced[pid]["source_ids"]:
        tot+=1
        if sid in set(x2file.values()): present+=1
        if sid in citedfiles: citedelse+=1
print()
print("person->document links in the 97 :",tot)
print("  document EXISTS as SOUR record :",present)
print("  document cited SOMEWHERE in ged:",citedelse)
print("  document nowhere cited at all  :",tot-citedelse)
