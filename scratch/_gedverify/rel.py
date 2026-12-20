import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
P150=json.load(open('record/persons.json',encoding='utf-8'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
if G and G[-1]=='' : G=G[:-1]
print('ged lines',len(G))

# --- parse ged
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)',l)
    if m:
        cur={'xref':m.group(1),'tag':m.group(2),'start':i+1,'lines':[]}
        recs.append(cur)
    elif cur is not None:
        cur['lines'].append((i+1,l))
indi={r['xref']:r for r in recs if r['tag']=='INDI'}
fam={r['xref']:r for r in recs if r['tag']=='FAM'}
print('INDI',len(indi),'FAM',len(fam),'SOUR',sum(1 for r in recs if r['tag']=='SOUR'))

def sub(r,tag):
    return [(ln,l) for ln,l in r['lines'] if l.startswith('1 '+tag)]

gfam={}
for x,r in fam.items():
    h=[re.match(r'1 HUSB @([^@]+)@',l).group(1) for ln,l in sub(r,'HUSB')]
    w=[re.match(r'1 WIFE @([^@]+)@',l).group(1) for ln,l in sub(r,'WIFE')]
    c=[re.match(r'1 CHIL @([^@]+)@',l).group(1) for ln,l in sub(r,'CHIL')]
    gfam[x]={'husb':h,'wife':w,'chil':c,'start':r['start']}

gfamc=collections.defaultdict(list); gfams=collections.defaultdict(list)
for x,r in indi.items():
    for ln,l in sub(r,'FAMC'): gfamc[x].append(re.match(r'1 FAMC @([^@]+)@',l).group(1))
    for ln,l in sub(r,'FAMS'): gfams[x].append(re.match(r'1 FAMS @([^@]+)@',l).group(1))

# --- independent rebuild (mirror of build.py 266-281 but written fresh)
famkey={};famrec=[]
for p in P:
    f,m=p.get('father_id'),p.get('mother_id')
    if not (f or m): continue
    k=(f,m)
    if k not in famkey:
        famkey[k]=f"F{len(famrec)+1:04d}"
        famrec.append({'id':famkey[k],'husb':f,'wife':m,'chil':[]})
    next(r for r in famrec if r['id']==famkey[k])['chil'].append(p['id'])
print('expected FAM',len(famrec))

diff=0
for r in famrec:
    g=gfam.get(r['id'])
    if g is None: print('MISSING FAM',r['id']); diff+=1; continue
    eh=[r['husb']] if r['husb'] else []
    ew=[r['wife']] if r['wife'] else []
    if g['husb']!=eh or g['wife']!=ew or g['chil']!=r['chil']:
        print('DIFF',r['id'],'exp',eh,ew,r['chil'],'got',g['husb'],g['wife'],g['chil']); diff+=1
print('fam diffs',diff, 'extra in ged',sorted(set(gfam)-{r["id"] for r in famrec}))
