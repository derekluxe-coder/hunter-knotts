import json,re,collections
g=open('record/hunter-knotts.ged',encoding='utf-8').read().splitlines()
# parse FAM: husb/wife/chil ; parse INDI FAMC
fam={}; cur=None; curtype=None
indi_famc=collections.defaultdict(list)
for ln in g:
    m=re.match(r'^0 @(\w+)@ (INDI|FAM)$',ln)
    if m: cur,curtype=m.group(1),m.group(2); fam.setdefault(cur,{'HUSB':[],'WIFE':[],'CHIL':[]}) if curtype=='FAM' else None; continue
    if ln.startswith('0 '): cur=None;curtype=None; continue
    if curtype=='FAM':
        m=re.match(r'^1 (HUSB|WIFE|CHIL) @(\w+)@$',ln)
        if m: fam[cur][m.group(1)].append(m.group(2))
    elif curtype=='INDI':
        m=re.match(r'^1 FAMC @(\w+)@$',ln)
        if m: indi_famc[cur].append(m.group(1))
# ahnentafel walk from P0001
ahn={}; q=[('P0001',1)]
while q:
    pid,n=q.pop(0)
    if pid in ahn: continue
    ahn[pid]=n
    for f in indi_famc.get(pid,[]):
        for h in fam[f]['HUSB']: q.append((h,2*n))
        for w in fam[f]['WIFE']: q.append((w,2*n+1))
print('ahn recovered by FAM walk:',len(ahn))
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in pj}
have=[p for p in pj if p.get('ahn')]
print('persons_joined with ahn:',len(have))
ok=bad=miss=0; bads=[]
for p in have:
    exp=sorted(p['ahn']); got=ahn.get(p['id'])
    if got is None: miss+=1; bads.append(('MISSING',p['id'],p['ahn'],p.get('name')))
    elif got in exp: ok+=1
    else: bad+=1; bads.append(('MISMATCH',p['id'],p['ahn'],got,p.get('name')))
print('walk matches json ahn:',ok,'mismatch:',bad,'not reachable:',miss)
for b in bads[:10]: print('  ',b)
# extra: persons the walk assigned an ahn to but json says no ahn
extra=[(pid,n,byid.get(pid,{}).get('name')) for pid,n in ahn.items() if not byid.get(pid,{}).get('ahn')]
print('walk assigned ahn but json has none:',len(extra),extra[:5])

print('--- finding\'s own example ---')
print('P0085 recovered ahn from .ged FAM graph alone:', ahn.get('P0085'), '| name:', byid['P0085']['name'])
