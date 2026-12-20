import json,re,collections,sys,html,os
R='record/'
ged=open(R+'hunter-knotts.ged',encoding='utf-8').read(); L=ged.split('\n')
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
p150=json.load(open(R+'persons.json',encoding='utf-8'))
ev=json.load(open(R+'events.json',encoding='utf-8'))
src=json.load(open(R+'sources.json',encoding='utf-8'))
cf=json.load(open(R+'conflicts.json',encoding='utf-8'))
ng=json.load(open(R+'negatives.json',encoding='utf-8'))
w=sys.argv[1] if len(sys.argv)>1 else 'all'
def out(k,*a):
    if w in ('all',k): print(*a)

# A. absent tags
out('tags','--- tags the record has data for, count in the .ged ---')
for t in 'MARR CHR BAPM RESI OCCU IMMI EMIG CENS PROB NOTE QUAY REPO PAGE TEXT AUTH PUBL EVEN ASSO REFN CONC CONT'.split():
    pat = '^[0-9]+ (?:@' + chr(92) + 'S+@ )?' + t + chr(92) + 'b'
    out('tags', '  %-5s %d' % (t, len(re.findall(pat, ged, re.M))))

# B. event coverage
emitted={f["event_id"] for p in pj if not p.get("living") for k in("birth","death","burial")
         for f in [p.get(k)] if f and f.get("event_id")}
miss=[e for e in ev if e['event_id'] not in emitted]
out('events',f'\n--- events: {len(ev)} in record, {len(emitted)} reachable, {len(miss)} with NO representation ---')
for k,v in collections.Counter(e['type'] for e in miss).most_common(): out('events',f'  {v:4d}  {k}')

# C. marriage
mp=[p for p in pj if p.get('marriage')]
fam=re.findall(r'^0 (@F\d+@) FAM',ged,re.M)
out('marr',f'\n--- marriage: {len(mp)} persons carry a marriage fact, {len([e for e in ev if e["type"]=="marriage"])} marriage events, '
    f'{len(fam)} FAM records, ' + str(len(re.findall('^1 MARR', ged, re.M))) + ' MARR tags ---')

# D. confidence
by={tuple(x['ahn']):x for x in pj if x.get('ahn')}
nc={by[tuple(x['ahn'])]['id']:x['confidence'] for x in p150
    if x.get('confidence') and str(x['confidence']).upper()!='CONFIRMED' and tuple(x['ahn']) in by}
fact={p['id'] for p in pj if not p.get('living') for k in('birth','death','burial')
      for f in [p.get(k)] if f and str(f.get('confidence','')).upper() in('PROBABLE','UNVERIFIED')}
out('conf',f'\n--- confidence ---\n  persons.json grades: '
    f'{dict(collections.Counter(x.get("confidence") for x in p150))}')
out('conf',f'  non-CONFIRMED persons that became an INDI: {len(nc)}  {dict(collections.Counter(nc.values()))}')
out('conf',f'  persons with a PROBABLE/UNVERIFIED emitted BIRT/DEAT/BURI: {len(fact)}')
out('conf',f'  UNION carrying record doubt, shown as flat fact: {len(set(nc)|fact)} of {len(pj)}')
out('conf','  QUAY tags: %d   NOTE tags: %d' % (len(re.findall('QUAY',ged)), len(re.findall('^[0-9]+ NOTE',ged,re.M))))

# E. dates
nl=[p for p in pj if not p.get('living')]
nod=[p for p in nl if not(p.get('birth') or p.get('death') or p.get('burial'))]
yr=[p for p in nod if re.search(r'\b1[5-9]\d\d|20\d\d\b',p.get('life_string') or '')]
out('dates',f'\n--- dates: {len(nl)} non-living INDI, {len(nod)} emit no BIRT/DEAT/BURI, '
    f'{len(yr)} of those have a life_string naming a year, {len([p for p in nod if p.get("life_parsed")])} have parsed life_parsed ---')
for p in yr[:5]: out('dates',f'   {p["id"]}  {p["name"]}  "{p["life_string"]}"')

# F. sources
sidmap={};i=0
while i<len(L):
    if L[i].startswith('0 @S') and L[i].endswith(' SOUR'): sidmap[L[i].split(' ')[1]]=L[i+3][7:]; i+=4
    else: i+=1
cur=None; links=set(); have=set()
for l in L:
    if l.startswith('0 @') and l.endswith(' INDI'): cur=l.split('@')[1]
    elif l.startswith('0 '): cur=None
    elif cur and l.startswith('2 SOUR @'): links.add((cur,sidmap[l.split(' ')[2]])); have.add(cur)
rec={(p['id'],s) for p in pj for s in (p.get('source_ids') or [])}
used={l.split(' ')[2] for l in L if l.startswith('2 SOUR @')}
lost=0
for k,f in sidmap.items():
    r=next((x for x in src if x['id']==f),None)
    if r:
        full=html.unescape(re.sub(r'[\r\n\t]+',' ',(r.get('caption') or f)).strip())
        t=[L[i+1][7:] for i,l in enumerate(L) if l==f'0 {k} SOUR'][0]
        if t.endswith('…'): lost+=len(full)-len(t)+1
out('src',f'\n--- sources ---\n  person<->doc links: record {len(rec)}, .ged {len(links)}, dropped {len(rec-links)}')
out('src',f'  INDI with >=1 SOUR: {len(have)} of {len(pj)};  sourced=true persons with none: '
    f'{len([p for p in pj if p.get("sourced") and p["id"] not in have])}')
out('src',f'  SOUR records referenced by nothing: {len(set(sidmap)-used)} of {len(sidmap)}')
out('src',f'  TITL truncated at 200 chars: {sum(1 for k in sidmap if [L[i+1][7:] for i,l in enumerate(L) if l==f"0 {k} SOUR"][0].endswith("…"))};  caption chars discarded: {lost}')
out('src',f'  dropped citation chars {sum(len(x.get("citation") or "") for x in src)}, '
    f'transcription chars {sum(len(x.get("transcription") or "") for x in src)}, '
    f'repository strings {len([x for x in src if x.get("repository")])}')

# G. notes / conflicts / negatives / conclusions
out('notes',f'\n--- prose ---\n  person notes: {sum(len(p["notes"]) for p in pj)} notes / '
    f'{sum(len(n) for p in pj for n in p["notes"])} chars across {len([p for p in pj if p["notes"]])} persons -> 0 NOTE tags')
out('notes',f'  conflicts {len(cf)} ({sum(len(c.get("text") or "") for c in cf)} chars) -> 0 tags')
out('notes',f'  negatives {len(ng)} ({sum(len(n.get("text") or "") for n in ng)} chars) -> 0 tags')
out('notes',f'  kin_raw sibling rows {sum(len(p["kin_raw"]) for p in pj if p.get("kin_raw"))} -> '
    f'{len([1 for p in pj if p.get("kin_raw")])} persons; page field on {len([p for p in pj if p.get("page")])} persons -> 0 tags')
out('notes',f'  record/conclusions.json exists: {os.path.exists(R+"conclusions.json")}  (graded conclusions written: 0)')
out('notes',f'  .ged bytes {os.path.getsize(R+"hunter-knotts.ged")} vs omitted prose chars '
    f'{sum(len(n) for p in pj for n in p["notes"])+sum(len(c.get("text") or "") for c in cf)+sum(len(n.get("text") or "") for n in ng)+lost}')
