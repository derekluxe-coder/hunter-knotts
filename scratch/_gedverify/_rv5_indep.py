import json,re,sys,collections
ged_path=sys.argv[1]
G=open(ged_path,encoding='utf-8').read()
L=G.split('\n')
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
src=json.load(open('record/sources.json',encoding='utf-8'))

# --- map @S..@ -> underlying source id, purely by structure (no fixed offsets) ---
sid={}
cur=None
for l in L:
    m=re.match(r'^0 (@S\d+@) SOUR$',l)
    if m: cur=m.group(1); continue
    if l.startswith('0 '): cur=None; continue
    if cur and l.startswith('1 OBJE'): pass
    if cur:
        m2=re.match(r'^[23] FILE (.+)$',l)
        if m2 and cur not in sid: sid[cur]=m2.group(1)
print('SOUR records in ged:',len(re.findall(r'^0 @S\d+@ SOUR$',G,re.M)),' mapped via FILE:',len(sid))

# --- which record-context each level-2 SOUR sits in ---
ctx=None; ctxtype=None; sub=None
links=set(); have=set(); famsour=0; indisour_lvl1=0
persour=collections.Counter()
for l in L:
    m=re.match(r'^0 (@[A-Z]\d+@) (INDI|FAM)$',l)
    if m: ctx=m.group(1).strip('@'); ctxtype=m.group(2); sub=None; continue
    if l.startswith('0 '): ctx=None; ctxtype=None; sub=None; continue
    m=re.match(r'^1 ([A-Z]+)',l)
    if m: sub=m.group(1)
    if re.match(r'^1 SOUR @',l):
        indisour_lvl1+=1
    if re.match(r'^2 SOUR @',l):
        s=l.split(' ')[2]
        if ctxtype=='FAM': famsour+=1
        if ctxtype=='INDI':
            links.add((ctx,sid.get(s)))
            have.add(ctx)
            persour[sub]+=1
print('level-2 SOUR by parent tag:',dict(persour),' total',sum(persour.values()))
print('level-1 SOUR pointers:',indisour_lvl1,'  SOUR lines inside FAM:',famsour)

# --- record truth ---
rec={(p['id'],s) for p in pj for s in (p.get('source_ids') or [])}
print('record person<->doc links (persons_joined.source_ids):',len(rec))
print('ged  person<->doc links:',len(links))
print('dropped:',len(rec-links))
print('INDI with >=1 SOUR:',len(have),'of',len(pj))
sourced_true=[p for p in pj if p.get('sourced')]
print('persons sourced=true:',len(sourced_true),'  of those with no SOUR in ged:',len([p for p in sourced_true if p['id'] not in have]))
used={l.split(' ')[2] for l in L if re.match(r'^[12] SOUR @',l)}
allS=set(re.findall(r'^0 (@S\d+@) SOUR$',G,re.M))
print('SOUR records referenced by nothing:',len(allS-used),'of',len(allS))
