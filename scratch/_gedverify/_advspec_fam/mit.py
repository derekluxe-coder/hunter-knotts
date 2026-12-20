import json,re,collections
R='C:/users/derek/hunter-knotts/'
L=open(R+'scratch/_gedverify/_audited_59bd9eb.ged',encoding='utf-8').read().split('\n')
E=json.load(open(R+'record/events.json',encoding='utf-8'))
files=[l[7:] for l in L if l.startswith('2 FILE ')]
ptr={f'@S{i+1}@':files[i] for i in range(len(files))}
# per-INDI cited docs
cur=None;kind=None;indi_docs=collections.defaultdict(set);fam={}
for l in L:
    m=re.match(r'^0 @([^@]+)@ (\w+)',l)
    if m: cur,kind=m.group(1),m.group(2); fam.setdefault(cur,{'h':None,'w':None,'c':[]}) if kind=='FAM' else None; continue
    if kind=='INDI' and l.startswith('2 SOUR ') and l[7:] in ptr: indi_docs[cur].add(ptr[l[7:]])
    if kind=='FAM':
        if l.startswith('1 HUSB '): fam[cur]['h']=l[7:].strip('@')
        elif l.startswith('1 WIFE '): fam[cur]['w']=l[7:].strip('@')
        elif l.startswith('1 CHIL '): fam[cur]['c'].append(l[7:].strip('@'))
# parentage docs per child person id
pd=collections.defaultdict(set)
for e in E:
    if e.get('type')=='parentage':
        for pid in [e.get("person_id")]:
            if pid: pd[pid] |= set(e.get('source_ids') or [])
reach=0;bare=0;nolink=0
for f,r in fam.items():
    members=[x for x in [r['h'],r['w']]+r['c'] if x]
    want=set()
    for c in r['c']: want |= pd.get(c,set())
    if not want: nolink+=1; continue
    have=set()
    for mmb in members: have |= indi_docs.get(mmb,set())
    if want & have: reach+=1
    else: bare+=1
print('FAM records total                                      :',len(fam))
print('  FAM whose parentage doc IS cited on a linked INDI     :',reach)
print('  FAM whose parentage doc is cited NOWHERE on members   :',bare)
print('  FAM with no parentage event in events.json at all     :',nolink)
