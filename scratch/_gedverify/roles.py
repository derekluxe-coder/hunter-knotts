import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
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
inF=set(); gf={}; gm={}; sp=collections.defaultdict(set)
for x,f in F.items():
    inF|=set(f['h']+f['w']+f['c'])
    for c in f['c']:
        if f['h']: gf[c]=f['h'][0]
        if f['w']: gm[c]=f['w'][0]
    for a in f['h']:
        for b in f['w']: sp[a].add(b); sp[b].add(a)
print('== persons carrying a `role` (relationship prose) ==')
rel=re.compile(r'\b(wife|husband|son|daughter|child|brother|sister|uncle|aunt|cousin|mother|father|widow|niece|nephew)\b',re.I)
n=0
for p in P:
    r=p.get('role')
    if not r: continue
    n+=1
    kin = bool(rel.search(r))
    print(f"  {p['id']} {p['name']!r}  role={r!r}  kin={kin}  FAMC_father={gf.get(p['id'])} FAMC_mother={gm.get(p['id'])} spouses={sorted(sp.get(p['id'],[]))} {'IN' if p['id'] in inF else 'ISOLATED'}")
print(' total with role:',n)
print('\n== the four one-parent FAM records ==')
for x,f in F.items():
    if not (f['h'] and f['w']):
        c=f['c'][0]
        print(f"  {x} (line {f['ln']}) husb={f['h']} wife={f['w']} chil={f['c']}")
        for i in f['h']+f['w']+f['c']:
            p=byid[i]; print('     ',i,repr(p['name']),'ahn',p['ahn'])
        a=byid[c]['ahn']
        if a: print('      -> child ahn',a[0],'; ahn',2*a[0],'and',2*a[0]+1,'=',[q['id'] for q in P if q['ahn'] and q['ahn'][0] in (2*a[0],2*a[0]+1)])
