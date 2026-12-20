import json,re,collections
R='C:/users/derek/hunter-knotts/'
L=open(R+'scratch/_gedverify/_audited_59bd9eb.ged',encoding='utf-8').read().split('\n')
E=json.load(open(R+'record/events.json',encoding='utf-8'))
P=json.load(open(R+'record/persons_joined.json',encoding='utf-8'))
ahn2id={}
for p in P:
    for a in (p.get('ahn') or []): ahn2id[a]=p['id']
name2id={p['name']:p['id'] for p in P}
files=[l[7:] for l in L if l.startswith('2 FILE ')]
ptr={f'@S{i+1}@':files[i] for i in range(len(files))}
cur=None;kind=None;indi_docs=collections.defaultdict(set);fam={}
for l in L:
    m=re.match(r'^0 @([^@]+)@ (\w+)',l)
    if m:
        cur,kind=m.group(1),m.group(2)
        if kind=='FAM': fam[cur]={'h':None,'w':None,'c':[]}
        continue
    if kind=='INDI' and l.startswith('2 SOUR ') and l[7:] in ptr: indi_docs[cur].add(ptr[l[7:]])
    if kind=='FAM':
        if l.startswith('1 HUSB '): fam[cur]['h']=l[7:].strip('@')
        elif l.startswith('1 WIFE '): fam[cur]['w']=l[7:].strip('@')
        elif l.startswith('1 CHIL '): fam[cur]['c'].append(l[7:].strip('@'))
pd=collections.defaultdict(set)
for e in E:
    if e.get('type')!='parentage': continue
    pid=e.get('person_id') or ahn2id.get(e.get('person_ahn')) or name2id.get(e.get('person_name'))
    if pid: pd[pid] |= set(e.get('source_ids') or [])
print('parentage events resolved to a person:',len(pd),'of 42 events')
reach=bare=nolink=0
for f,r in fam.items():
    members=[x for x in [r['h'],r['w']]+r['c'] if x]
    want=set()
    for c in r['c']: want |= pd.get(c,set())
    if not want: nolink+=1; continue
    have=set()
    for mb in members: have |= indi_docs.get(mb,set())
    if want & have: reach+=1
    else: bare+=1
print('FAM total:',len(fam))
print('  parentage doc IS cited on some linked INDI :',reach)
print('  parentage doc cited NOWHERE on members     :',bare)
print('  no parentage event for any child           :',nolink)
