import json,re,collections
E=json.load(open('record/events.json',encoding='utf-8'))
S=json.load(open('record/sources.json',encoding='utf-8'))
by={s['id']:s for s in S}
par=[e for e in E if e.get('type')=='parentage']
mar=[e for e in E if e.get('type')=='marriage']
pd={s for e in par for s in (e.get('source_ids') or [])}
md={s for e in mar for s in (e.get('source_ids') or [])}
print('parentage events:',len(par),'distinct source ids:',len(pd))
print('marriage  events:',len(mar),'distinct source ids:',len(md))
print('union:',len(pd|md),'  overlap between the two sets:',len(pd&md))
print('parentage events with ZERO source_ids:',sum(1 for e in par if not (e.get('source_ids') or [])))
print('marriage  events with ZERO source_ids:',sum(1 for e in mar if not (e.get('source_ids') or [])))
# which of these ids exist in sources.json at all
print('parentage ids missing from sources.json:',sorted(x for x in pd if x not in by))
print('marriage  ids missing from sources.json:',sorted(x for x in md if x not in by))

# --- what IS cited in the ged, by document id (2 FILE carries the source id) ---
L=open('scratch/_gedverify/_audited_59bd9eb.ged',encoding='utf-8').read().split('\n')
ptr={}
cur=None
for l in L:
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m: cur=m.group(1)
    elif l.startswith('0 '): cur=None
    elif cur and l.startswith('2 FILE '): ptr['@%s@'%cur]=l[7:]
cited={ptr[l[7:]] for l in L if l.startswith('2 SOUR ') and l[7:] in ptr}
print('\ndistinct documents cited anywhere in the .ged:',len(cited))
print('parentage docs ALSO cited elsewhere in the .ged:',len(pd&cited),'of',len(pd))
print('marriage  docs ALSO cited elsewhere in the .ged:',len(md&cited),'of',len(md))
print('union docs cited somewhere in the .ged        :',len((pd|md)&cited),'of',len(pd|md))
print('union docs NOWHERE in the .ged as a citation  :',len((pd|md)-cited))
# do they at least exist as 0 @Sn@ SOUR records?
allrec=set(ptr.values())
print('union docs present as a SOUR RECORD in the .ged:',len((pd|md)&allrec),'of',len(pd|md))
