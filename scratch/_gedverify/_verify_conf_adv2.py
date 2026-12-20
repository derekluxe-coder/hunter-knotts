import json, re, collections
P=json.load(open('record/persons.json',encoding='utf-8'))
PJ=json.load(open('record/persons_joined.json',encoding='utf-8'))
IDM=json.load(open('record/idmap.json',encoding='utf-8'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')

# fact-level confidence on emitted BIRT/DEAT/BURI
fc=collections.Counter(); ppl=set(); emitted=0
for p in PJ:
    if p.get('living'): continue
    for key in ('birth','death','burial'):
        f=p.get(key)
        if f:
            emitted+=1
            fc[f.get('confidence')]+=1
            if f.get('confidence') not in ('CONFIRMED',):
                ppl.add(p['id'])
print("emitted BIRT/DEAT/BURI facts:", emitted)
print("fact confidence tally:", dict(fc))
nonconf_facts=sum(v for k,v in fc.items() if k!='CONFIRMED')
print("non-CONFIRMED-exact facts:", nonconf_facts, "  persons holding one:", len(ppl))
strict_non = sum(v for k,v in fc.items() if k not in ('CONFIRMED',) and not str(k).startswith('CONFIRMED'))
print("strictly PROBABLE/UNVERIFIED-ish facts:", strict_non)
ppl2={p['id'] for p in PJ if not p.get('living') for key in ('birth','death','burial')
      if p.get(key) and p[key].get('confidence') not in ('CONFIRMED',) and not str(p[key].get('confidence')).startswith('CONFIRMED')}
print("persons with a strictly non-CONFIRMED emitted fact:", len(ppl2))

# map persons.json -> ged id via ahn
ahn2ged={}
for p in PJ:
    for a in (p.get('ahn') or []): ahn2ged.setdefault(a,p['id'])
nc_indi=collections.Counter(); nc_ids=set()
for p in P:
    g=p.get('confidence')
    if g in (None,'CONFIRMED'): continue
    gid=None
    for a in (p.get('ahn') or []):
        if a in ahn2ged: gid=ahn2ged[a]; break
    if gid:
        nc_indi[g]+=1; nc_ids.add(gid)
print("\nnon-CONFIRMED persons resolving to an INDI:", len(nc_ids), dict(nc_indi))
U=ppl2|nc_ids
print("UNION:", len(U), "of", sum(1 for l in G if re.match(r'^0 @\w+@ INDI$',l)))

# are all 31 wired into FAMC/FAMS?
txt="\n".join(G)
nowire=[i for i in nc_ids if not re.search(r'^1 FAM[CS] ', "\n".join(
    txt.split("0 @%s@ INDI\n"%i)[1].split("\n0 @")[0].split("\n")) , re.M)] if nc_ids else []
print("non-CONFIRMED INDIs with NO FAMC/FAMS:", nowire)

# what could 117 be?
print("\npersons.json with notes:", sum(1 for p in P if p.get('notes')))
print("persons.json with source_ids:", sum(1 for p in P if p.get('source_ids')))
print("persons_joined sourced:", sum(1 for p in PJ if p.get('sourced')))
