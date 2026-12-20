import json,re,collections
E=json.load(open('record/events.json',encoding='utf-8'))
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
def clean(s): return re.sub(r"\s*\(.*?\)\s*$","",s or "").strip()
name2=collections.defaultdict(list)
for p in P:
    name2[p['name'].lower()].append(p['id'])
    name2[clean(p['name']).lower()].append(p['id'])
by_ahn={a:p['id'] for p in P for a in (p['ahn'] or [])}
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'x':m.group(1),'t':m.group(2),'ln':i+1,'L':[]}; recs.append(cur)
    elif cur is not None: cur['L'].append((i+1,l))
F={r['x']:{'h':[re.match(r'1 HUSB @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 HUSB')],
           'w':[re.match(r'1 WIFE @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 WIFE')],
           'c':[re.match(r'1 CHIL @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 CHIL')],
           'ln':r['ln']} for r in recs if r['t']=='FAM'}
gf={};gm={}
for x,f in F.items():
    for c in f['c']:
        if f['h']: gf[c]=f['h'][0]
        if f['w']: gm[c]=f['w'][0]

def resolve(nm):
    if not nm: return None
    n=clean(nm).lower()
    m=re.search(r'\(P(\d{4})\)',nm)
    if m: return 'P'+m.group(1)
    v=name2.get(n) or name2.get(nm.lower())
    return v[0] if v and len(set(v))==1 else (v[0] if v else None)

lost=[];ok=[];partial=[]
for e in E:
    if e.get('type')!='parentage': continue
    pr=[x for x in (e.get('parents') or []) if x]
    if not pr: continue
    subj = by_ahn.get(e['person_ahn']) if e.get('person_ahn') is not None else resolve(e.get('person_name'))
    if subj is None:
        lost.append((e['event_id'],e.get('person_name'),'SUBJECT UNRESOLVED',pr)); continue
    rp=[resolve(x) for x in pr]
    got=(gf.get(subj),gm.get(subj))
    if got==(None,None):
        lost.append((e['event_id'],subj,byid[subj]['name'],'parents named:',list(zip(pr,rp)),'-> NO FAMC in ged'))
    else:
        exp=[r for r in rp if r]
        bad=[r for r in exp if r not in got]
        if bad: partial.append((e['event_id'],subj,byid[subj]['name'],'named',list(zip(pr,rp)),'ged',got))
        else: ok.append(e['event_id'])
print('parentage events with >=1 named parent:',len(lost)+len(partial)+len(ok))
print('  fully represented in FAM graph:',len(ok))
print('  subject has NO parents in FAM graph at all:',len(lost))
for x in lost: print('    ',x)
print('  named parent not matched by FAM pointer:',len(partial))
for x in partial: print('    ',x)
