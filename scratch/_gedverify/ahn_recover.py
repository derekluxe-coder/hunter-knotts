import re,json,collections
g=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
cur=None; typ=None
indi={}; fam={}
for ln in g:
    m=re.match(r'^0 @([^@]+)@ (INDI|FAM)$',ln)
    if m:
        cur,typ=m.group(1),m.group(2)
        (indi if typ=='INDI' else fam)[cur]={'famc':None,'fams':[],'husb':None,'wife':None,'chil':[]}
        continue
    if ln.startswith('0 '): cur=None; continue
    if cur is None: continue
    d=(indi if typ=='INDI' else fam)[cur]
    m=re.match(r'^1 (FAMC|FAMS|HUSB|WIFE|CHIL) @([^@]+)@$',ln)
    if m:
        t,v=m.group(1),m.group(2)
        if t=='FAMC': d['famc']=v
        elif t=='FAMS': d['fams'].append(v)
        elif t=='CHIL': d['chil'].append(v)
        else: d[t.lower()]=v
# walk ahnentafel from @P0001@
ahn={}; q=[('P0001',1)]
while q:
    pid,a=q.pop(0)
    ahn.setdefault(pid,a)
    f=indi.get(pid,{}).get('famc')
    if not f: continue
    h=fam.get(f,{}).get('husb'); w=fam.get(f,{}).get('wife')
    if h and h not in ahn: q.append((h,2*a))
    if w and w not in ahn: q.append((w,2*a+1))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))['by_ahn']
truth={v:int(k) for k,v in idmap.items()}
print('INDI in file:',len(indi))
print('recovered by FAM walk:',len(ahn))
print('idmap by_ahn entries:',len(truth))
ok=sum(1 for p,a in ahn.items() if truth.get(p)==a)
bad=[(p,a,truth.get(p)) for p,a in ahn.items() if truth.get(p)!=a]
print('walk matches idmap:',ok,' mismatches:',len(bad))
print('mismatch sample:',bad[:8])
missed=[p for p in truth if p not in ahn]
print('in idmap but NOT recovered by walk:',len(missed),missed[:10])
noahn=[p for p in indi if p not in truth]
print('INDI with no ahn in idmap at all:',len(noahn))
