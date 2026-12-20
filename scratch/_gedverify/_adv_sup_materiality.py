# Materiality test for finding sources-citations #9 (superseded SOUR records)
import json,re,collections
S=json.load(open('record/sources.json',encoding='utf-8'))
srcmap={s['id']:f"@S{i+1}@" for i,s in enumerate(S)}
ged=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
cited=collections.Counter()
for l in ged:
    m=re.match(r'^[12] SOUR (@S\d+@)$',l)
    if m: cited[m.group(1)]+=1
allx=[f"@S{i+1}@" for i in range(len(S))]
orph=[x for x in allx if cited[x]==0]
sup=set(srcmap[s['id']] for s in S if s.get('superseded_by'))
print("SOUR records emitted:",sum(1 for l in ged if re.match(r'^0 @S\d+@ SOUR$',l)))
print("citation lines:",sum(cited.values()),"| distinct sources cited:",len(cited))
print("ORPHAN (0 citations):",len(orph),"of",len(allx),
      "| superseded among them:",len(sup&set(orph)),
      "| orphan NOT superseded:",len(set(orph)-sup))
keys=collections.Counter()
for s in S: keys.update(s.keys())
emitted={'id','caption'}
print("sources.json fields dropped by the emitter (emitter carries id->FILE, caption->TITL only):")
for k,c in keys.most_common():
    if k not in emitted: print(f"   {k}: {c} entries")
