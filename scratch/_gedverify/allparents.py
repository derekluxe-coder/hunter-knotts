import json,re,collections
E=json.load(open('record/events.json',encoding='utf-8'))
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
by_ahn={a:p['id'] for p in P for a in (p['ahn'] or [])}
def clean(s): return re.sub(r"\s*\(.*?\)\s*$","",s or "").strip()
n2=collections.defaultdict(set)
for p in P: n2[clean(p['name']).lower()].add(p['id'])
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'x':m.group(1),'t':m.group(2),'ln':i+1,'L':[]}; recs.append(cur)
    elif cur is not None: cur['L'].append((i+1,l))
famc={}
for r in recs:
    if r['t']=='INDI':
        for _,l in r['L']:
            if l.startswith('1 FAMC'): famc[r['x']]=re.match(r'1 FAMC @([^@]+)@',l).group(1)
ev_with_parents=[e for e in E if e.get('parents')]
print('events carrying a non-empty `parents` list:',len(ev_with_parents),
      ' types:',collections.Counter(e['type'] for e in ev_with_parents))
orph=[]
for e in ev_with_parents:
    pid = by_ahn.get(e['person_ahn']) if e.get('person_ahn') is not None else None
    if pid is None:
        s=n2.get(clean(e.get('person_name') or '').lower())
        pid = list(s)[0] if s and len(s)==1 else None
    if pid is None: orph.append((e['event_id'],e['type'],e.get('person_name'),'SUBJECT UNRESOLVED',e['parents'])); continue
    if pid not in famc:
        orph.append((e['event_id'],e['type'],pid,byid[pid]['name'],'NO FAMC',e['parents']))
print('\nstated-parentage assertions the .ged does NOT represent:',len(orph))
for o in orph: print('  ',o)
# plus role-stated
rel=re.compile(r'\b(son|daughter|child) of\b',re.I)
print('\n`role` fields stating parentage with no FAMC:')
for p in P:
    if p.get('role') and rel.search(p['role']) and p['id'] not in famc:
        print('  ',p['id'],p['name'],'| role:',p['role'])
print('\n`role` fields stating a spouse with no FAMS:')
fams=set()
for r in recs:
    if r['t']=='INDI' and any(l.startswith('1 FAMS') for _,l in r['L']): fams.add(r['x'])
for p in P:
    if p.get('role') and re.search(r'\b(wife|husband) of\b',p['role'],re.I) and p['id'] not in fams:
        print('  ',p['id'],p['name'],'| role:',p['role'])
