import json, re, collections
R='record/'
ged=open(R+'hunter-knotts.ged',encoding='utf-8').read().split('\n')
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
pr=json.load(open(R+'persons.json',encoding='utf-8'))
src=json.load(open(R+'sources.json',encoding='utf-8'))
print('persons.json',len(pr),'persons_joined',len(pj),'sources',len(src))

# --- record-side links
links_pj=set()
for p in pj:
    for s in (p.get('source_ids') or []): links_pj.add((p['id'],s))
print('record links via persons_joined.source_ids:',len(links_pj))
links_src=set()
npeople=0
for s in src:
    pl=s.get('people') or []
    npeople+=len(pl)
    for pid in pl: links_src.add((pid,s['id']))
print('record links via sources.json .people:',len(links_src),'(raw people entries',npeople,')')

# --- ged-side: srcmap  @Sn@ -> source id  (order of sources.json)
srcmap={}
sn=1
for s in src:
    srcmap[s['id']]=f'@S{sn}@'; sn+=1
rev={v:k for k,v in srcmap.items()}

# parse ged
cur=None; curtype=None
ged_links=set()
indi_with_sour=set()
all_indi=[]
fam_sour=0
referenced=set()
in_fam=None
for i,l in enumerate(ged,1):
    m=re.match(r'^0 @(\w+)@ (INDI|FAM|SOUR|SUBM)$',l)
    if m:
        cur=m.group(1); curtype=m.group(2)
        if curtype=='INDI': all_indi.append(cur)
        continue
    if l.startswith('0 '): cur=None;curtype=None;continue
    m=re.match(r'^[12] SOUR (@S\d+@)$',l)
    if m:
        ptr=m.group(1); referenced.add(ptr)
        if curtype=='INDI':
            indi_with_sour.add(cur); ged_links.add((cur,rev[ptr]))
        elif curtype=='FAM':
            fam_sour+=1
print('ged INDI records:',len(all_indi))
print('ged distinct person<->doc links:',len(ged_links))
print('ged level-2 SOUR ptr lines total:',sum(1 for l in ged if re.match(r'^2 SOUR @S\d+@$',l)))
print('INDI with >=1 SOUR:',len(indi_with_sour),'of',len(all_indi),'-> without:',len(all_indi)-len(indi_with_sour))
print('SOUR lines inside FAM:',fam_sour)
print('SOUR records referenced by nothing:',len(src)-len(referenced),'of',len(src))

# sourced=true persons with no SOUR in ged
pjby={p['id']:p for p in pj}
st=[p['id'] for p in pj if p.get('sourced')]
missing=[i for i in st if i not in indi_with_sour]
print('sourced=true persons:',len(st),' of those with no SOUR in ged:',len(missing))
print('first 8 missing:',[(i,len(pjby[i].get('source_ids') or [])) for i in missing[:8]])
print('dropped links:',len(links_pj)-len(ged_links))
# are ged links a subset of record links?
print('ged links not in record links:',len(ged_links-links_pj))
