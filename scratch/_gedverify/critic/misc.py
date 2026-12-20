import json,re,collections,hashlib
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
src=json.load(open('record/sources.json',encoding='utf-8'))

# --- SOUR xref -> FILE map, duplicate FILE detection ---
cur=None;smap={};titl={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m: cur=m.group(1);continue
    if l.startswith('0 '): cur=None;continue
    if cur and l.startswith('2 FILE '): smap[cur]=(i,l[7:])
    if cur and l.startswith('1 TITL '): titl[cur]=(i,l[7:])
print('SOUR records:',len(smap))
c=collections.defaultdict(list)
for s,(i,f) in smap.items(): c[f].append((s,i))
dupf={f:v for f,v in c.items() if len(v)>1}
print('\n*** duplicate FILE values across different SOUR xrefs ***',len(dupf))
for f,v in dupf.items(): print('   %r -> %s'%(f,v))

# --- duplicate TITL ---
ct=collections.defaultdict(list)
for s,(i,t) in titl.items(): ct[t].append((s,i))
dupt={t:v for t,v in ct.items() if len(v)>1}
print('\n*** duplicate TITL values ***',len(dupt))
for t,v in dupt.items(): print('   %s  -> %r'%(v,t[:110]))

# --- source xref ORDER stability: is @Sn@ positional in sources.json? ---
ids=[s['id'] for s in src]
print('\nsources.json count:',len(ids))
ok=all(smap.get('S%d'%(k+1),(0,None))[1]==ids[k] for k in range(len(ids)) if 'S%d'%(k+1) in smap)
print('@Sn@ == sources.json[n-1].id for every emitted n:',ok)
mism=[(k+1,ids[k],smap.get('S%d'%(k+1),(0,None))[1]) for k in range(len(ids)) if 'S%d'%(k+1) in smap and smap['S%d'%(k+1)][1]!=ids[k]]
print('mismatches:',mism[:5])

# --- determinism: what in the file depends on wall clock? ---
print('\nHEAD lines 1-11:')
for i in range(11): print('  %2d| %s'%(i+1,lines[i]))
