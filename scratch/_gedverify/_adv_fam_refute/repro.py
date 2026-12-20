import json,re,collections,sys
GED=sys.argv[1] if len(sys.argv)>1 else 'record/hunter-knotts.ged'
L=open(GED,encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(L):
    m=re.match(r'^0 (?:@(\w+)@ )?(\w+)',l)
    if m: cur={'id':m.group(1),'tag':m.group(2),'lines':[]};recs.append(cur)
    elif cur is not None: cur['lines'].append(l)
fam=[r for r in recs if r['tag']=='FAM']
tags=collections.Counter(re.match(r'^\d+ (\w+)',x).group(1) for r in fam for x in r['lines'] if re.match(r'^\d+ \w+',x))
print('FAM records=%d  tags inside=%s'%(len(fam),dict(tags)))
print('SOUR lines at ANY level inside FAM =',sum(1 for r in fam for x in r['lines'] if re.match(r'^\d+ SOUR\b',x)))
print('MARR anywhere in file =',sum(1 for l in L if re.match(r'^\d+ MARR\b',l)))
E=json.load(open('record/events.json',encoding='utf-8'))
par=[e for e in E if e['type']=='parentage'];mar=[e for e in E if e['type']=='marriage']
pd={s for e in par for s in e.get('source_ids') or []};md={s for e in mar for s in e.get('source_ids') or []}
print('parentage events=%d docs=%d ; marriage events=%d docs=%d'%(len(par),len(pd),len(mar),len(md)))
print('TOTAL events=%d (finding said 86)  DISTINCT docs=%d (finding said 86; 46+40 double-counts %d shared)'
      %(len(par)+len(mar),len(pd|md),len(pd&md)))
ptr={};cur=None
for l in L:
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m:cur=m.group(1)
    elif l.startswith('0 '):cur=None
    elif cur and l.startswith('2 FILE '):ptr['@%s@'%cur]=l[7:]
cited={ptr[l[7:]] for l in L if l.startswith('2 SOUR ') and l[7:] in ptr}
U=pd|md
print('of those %d docs: emitted as a 0 @Sn@ SOUR record = %d ; cited via 2 SOUR on an INDI = %d ; cited NOWHERE = %d'
      %(len(U),len(U&set(ptr.values())),len(U&cited),len(U-cited)))
