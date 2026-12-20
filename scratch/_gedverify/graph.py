import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
if G[-1]=='': G=G[:-1]
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'xref':m.group(1),'tag':m.group(2),'start':i+1,'lines':[]}; recs.append(cur)
    elif cur is not None: cur['lines'].append((i+1,l))
indi={r['xref']:r for r in recs if r['tag']=='INDI'}
famr={r['xref']:r for r in recs if r['tag']=='FAM'}
def s1(r,tag): return [(ln,re.match(r'1 '+tag+r' @([^@]+)@',l).group(1)) for ln,l in r['lines'] if re.match(r'1 '+tag+r' @',l)]
F={x:{'husb':s1(r,'HUSB'),'wife':s1(r,'WIFE'),'chil':s1(r,'CHIL'),'ln':r['start']} for x,r in famr.items()}
famc={x:s1(r,'FAMC') for x,r in indi.items()}
fams={x:s1(r,'FAMS') for x,r in indi.items()}
allx={r['xref'] for r in recs if r['xref']}

print("== 1. structural ==")
print(' INDI',len(indi),'FAM',len(F))
print(' FAM with no CHIL:',[(x,F[x]['ln']) for x in F if not F[x]['chil']])
print(' FAM with no HUSB and no WIFE:',[x for x in F if not F[x]['husb'] and not F[x]['wife']])
print(' FAM with >1 HUSB or >1 WIFE:',[x for x in F if len(F[x]['husb'])>1 or len(F[x]['wife'])>1])
print(' FAM with only one spouse:',[(x,F[x]['ln'],F[x]['husb'],F[x]['wife'],len(F[x]['chil'])) for x in F if not (F[x]['husb'] and F[x]['wife'])])

print("\n== 2. pointer targets ==")
bad=[(x,'HUSB',v,ln) for x in F for ln,v in F[x]['husb'] if v not in indi]
bad+=[(x,'WIFE',v,ln) for x in F for ln,v in F[x]['wife'] if v not in indi]
bad+=[(x,'CHIL',v,ln) for x in F for ln,v in F[x]['chil'] if v not in indi]
bad+=[(x,'FAMC',v,ln) for x in famc for ln,v in famc[x] if v not in F]
bad+=[(x,'FAMS',v,ln) for x in fams for ln,v in fams[x] if v not in F]
print(' dangling family pointers:',len(bad),bad[:10])

print("\n== 3. reciprocity ==")
# FAMS present but person not HUSB/WIFE there
e1=[(p,f,ln) for p in fams for ln,f in fams[p] if f in F and p not in [v for _,v in F[f]['husb']]+[v for _,v in F[f]['wife']]]
print(' FAMS without matching HUSB/WIFE:',len(e1),e1[:10])
spouses=collections.defaultdict(set)
for x in F:
    for _,v in F[x]['husb']+F[x]['wife']: spouses[v].add(x)
e2=[(v,sorted(xs-{f for _,f in fams.get(v,[])})) for v,xs in spouses.items() if xs-{f for _,f in fams.get(v,[])}]
print(' HUSB/WIFE without matching FAMS:',len(e2),e2[:10])
kids=collections.defaultdict(set)
for x in F:
    for _,v in F[x]['chil']: kids[v].add(x)
e3=[(v,sorted(xs)) for v,xs in kids.items() if {f for _,f in famc.get(v,[])}!=xs]
print(' CHIL without matching FAMC (or mismatch):',len(e3),e3[:10])
e4=[(p,f) for p in famc for ln,f in famc[p] if f in F and p not in [v for _,v in F[f]['chil']]]
print(' FAMC without matching CHIL:',len(e4),e4[:10])
print(' persons with >1 FAMC:',[(p,famc[p]) for p in famc if len(famc[p])>1])
print(' persons appearing as CHIL in >1 FAM:',[(v,sorted(xs)) for v,xs in kids.items() if len(xs)>1])

print("\n== 4. living ==")
liv=[p['id'] for p in P if p.get('living')]
print(' suppressed:',liv)
for l in liv:
    print('  ',l,'FAMC',famc.get(l),'FAMS',fams.get(l),'as spouse in',sorted(spouses.get(l,[])),'as child in',sorted(kids.get(l,[])))

print("\n== 5. cycles / generations ==")
par={}
for x in F:
    for _,c in F[x]['chil']:
        par[c]=[v for _,v in F[x]['husb']]+[v for _,v in F[x]['wife']]
def anc(p,seen=None):
    seen=seen or []
    if p in seen: return seen+[p]
    for q in par.get(p,[]):
        r=anc(q,seen+[p])
        if r: return r
    return None
cyc=[anc(p) for p in indi]
cyc=[c for c in cyc if c]
print(' cycles:',cyc[:5],'count',len(cyc))
