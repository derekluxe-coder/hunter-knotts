import json,collections
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in pj}
famkey,famrec={},[]
for p in pj:
    f,m=p.get('father_id'),p.get('mother_id')
    if not (f or m): continue
    k=(f,m)
    if k not in famkey:
        famkey[k]=f"F{len(famrec)+1:04d}"
        famrec.append({'id':famkey[k],'husb':f,'wife':m,'chil':[]})
    famrec[[r['id'] for r in famrec].index(famkey[k])]['chil'].append(p['id'])
fams={}
for r in famrec:
    for role in ('husb','wife'):
        if r[role]: fams.setdefault(r[role],[]).append(r['id'])
fambyid={r['id']:r for r in famrec}
# collect marriage facts per FAM
perfam=collections.defaultdict(list)
for p in pj:
    m=p.get('marriage')
    if not m: continue
    for f in fams.get(p['id'],[]): perfam[f].append((p,m))
for fid in ('F0038','F0063','F0024'):
    print('===',fid, '-> husb',fambyid[fid]['husb'],'wife',fambyid[fid]['wife'])
    for p,m in perfam.get(fid,[]):
        print('   ',p['id'],p['name'],'| DATE',m['date'],'prec',m.get('precision'),'| PLAC',m.get('place'),'| sources',m.get('sources'))
    if fid not in perfam: print('    (no marriage fact)')
print()
# count lines a MARR exporter would add, dedup per FAM (first fact wins)
nD=nP=nS=0; nM=0
srcids=set()
for fid,lst in perfam.items():
    p,m=lst[0]
    nM+=1
    if m.get('date'): nD+=1
    if m.get('place'): nP+=1
    s=m.get('sources') or []
    nS+=len(s); srcids.update(s)
print('If exported one MARR per FAM: MARR',nM,'DATE',nD,'PLAC',nP,'SOUR',nS)
# union of all facts (both spouses) variant
nS2=sum(len(m.get('sources') or []) for lst in perfam.values() for _,m in lst)
print('SOUR counting BOTH spouses\' fact rows:',nS2)
# are those marriage sources cited anywhere in the ged?
ged=open('record/hunter-knotts.ged',encoding='utf-8').read()
missing=[s for s in sorted(srcids) if s not in ged]
print('marriage source ids not present anywhere in .ged:',len(missing),missing[:5])
