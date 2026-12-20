"""Completeness-critic reproductions. Run from repo root:
   PYTHONIOENCODING=utf-8 python scratch/_gedverify/critic/REPRO.py
Read-only: touches nothing outside scratch/_gedverify/critic/."""
import json,re,subprocess,hashlib,collections,html,unicodedata
G='record/hunter-knotts.ged'
raw=open(G,'rb').read(); lines=raw.decode('utf-8').split('\n')
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
src={s['id']:s for s in json.load(open('record/sources.json',encoding='utf-8'))}

def sh(*a): return subprocess.run(a,capture_output=True,text=True,encoding='utf-8').stdout

print('#1 ARTIFACT DRIFT')
print('   shipped md5 :',hashlib.md5(raw).hexdigest(),'lines',len(lines)-1,'bytes',len(raw))
print('   audit claimed: 59bd9ebfb89e7b91d13b134158836534 lines 2502 bytes 109470')
old=sh('git','show','8b5437c4:record/hunter-knotts.ged')
print('   audited blob md5:',hashlib.md5(old.encode()).hexdigest())
print('   manifest sha256 :',json.load(open('record/deploy_manifest.json',encoding='utf-8'))[G]['sha256'])
print('   actual sha256   :',hashlib.sha256(raw).hexdigest())

print('\n#2 XREF IDENTITY INSTABILITY ACROSS PUBLISHED BUILDS')
cs=sh('git','log','--format=%H','--',G).split()
def snap(t):
    nm={};fam={};cur=None;ct=None
    for l in t.split('\n'):
        m=re.match(r'^0 @(P\d+)@ INDI$',l)
        if m: cur,ct=m.group(1),'I'; continue
        m=re.match(r'^0 @(F\d+)@ FAM$',l)
        if m: cur,ct=m.group(1),'F'; fam[cur]={'HUSB':None,'WIFE':None,'CHIL':[]}; continue
        if l.startswith('0 '): cur=ct=None; continue
        if ct=='I' and l.startswith('1 NAME ') and cur not in nm: nm[cur]=l[7:]
        if ct=='F':
            m=re.match(r'^1 (HUSB|WIFE|CHIL) @(P\d+)@$',l)
            if m:
                if m.group(1)=='CHIL': fam[cur]['CHIL'].append(m.group(2))
                else: fam[cur][m.group(1)]=m.group(2)
    return nm,{f:(nm.get(d['HUSB']),nm.get(d['WIFE']),tuple(sorted(nm.get(c) for c in d['CHIL']))) for f,d in fam.items()}
snaps=[snap(sh('git','show',f'{c}:{G}')) for c in cs][::-1]
si={};sf={};ci=[];cf=[]
for nm,fm in snaps:
    for p,n in nm.items():
        if p in si and si[p]!=n: ci.append((p,si[p],n))
        si[p]=n
    for f,v in fm.items():
        if f in sf and sf[f]!=v: cf.append((f,sf[f],v))
        sf[f]=v
print('   INDI xrefs that changed person:',len(ci))
for x in ci: print('      @%s@ %r -> %r'%x)
print('   FAM xrefs that changed family :',len(cf))
for f,a,b in cf[:3]: print('      @%s@ HUSB %r -> %r'%(f,a[0],b[0]))

print('\n#3 OPEN CONFLICTS ASSERTED AS FLAT FACT')
conf={c['conflict_id']:c for c in json.load(open('record/conflicts.json',encoding='utf-8'))}
for cid,pid,ln in (('C026','P0017',147),('C053','P0023',211)):
    c=conf[cid]
    print('   %s [%s] %s'%(cid,c['status'],c['question'][:95]))
    print('      ged line %d: %s'%(ln,lines[ln-1]))
    print('      record grade:',(pj[pid].get('death') or pj[pid].get('birth') or {}).get('confidence'))
print('   C026 note:',conf['C026']['note'][-60:])
print('   QUAY in file:',sum(1 for l in lines if l.startswith('2 QUAY')),' NOTE in file:',sum(1 for l in lines if ' NOTE' in l))

print('\n#4 DEAT WHOSE PLACE IS A CEMETERY (and burial lost)')
CEM=re.compile(r'cemeter|gardens of memory',re.I); cur=None;tag=None;seen=collections.defaultdict(set);pl={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);tag=None;continue
    if l.startswith('0 '): cur=None;continue
    if cur and re.match(r'^1 (BIRT|DEAT|BURI)$',l): tag=l[2:]; seen[cur].add(tag); continue
    if cur and l.startswith('1 '): tag=None; continue
    if cur and tag=='DEAT' and l.startswith('2 PLAC '): pl[cur]=(i,l[7:])
for p,(i,v) in sorted(pl.items()):
    if CEM.search(v): print('   line %d %s %-24s DEAT PLAC=%r  BURI emitted=%s'%(i,p,pj[p]['name'][:24],v,'BURI' in seen[p]))

print('\n#5 DUPLICATE INDIVIDUAL P0130 / P0157')
for p in ('P0130','P0157'):
    e=[x for x in (pj[p].get('events') or []) if isinstance(x,dict)]
    print('   %s %-28r marriage/parentage date=%s place=%s'%(p,pj[p]['name'],e[0].get('date') if e else None,e[0].get('place') if e else None))
print('   ged SEX: P0130=%s  P0157=%s'%(
    [l for l in lines[1014:1018] if l.startswith('1 SEX')],[l for l in lines[820:824] if l.startswith('1 SEX')]))

print('\n#6 TRUNCATION DELETES CORRECTIONS')
cur=None;titl={};fl={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m: cur=m.group(1);continue
    if l.startswith('0 '): cur=None;continue
    if cur and l.startswith('1 TITL '): titl[cur]=(i,l[7:])
    if cur and l.startswith('2 FILE '): fl[cur]=l[7:]
MARK=re.compile(r'\*\*\* *CORRECTED|CORRECTED \d|SUPERSED|THIS IMAGE IS NOT|WITHDRAWN|CORRECTION',re.I)
tot=head=tail=0
for s,(i,t) in titl.items():
    u=re.sub(r'[\r\n\t]+',' ',html.unescape((src.get(fl.get(s)) or {}).get('caption') or '')).strip()
    m=MARK.search(u)
    if not m: continue
    tot+=1; kept=t[:-1] if t.endswith('…') else t
    if m.start()>=len(kept): tail+=1
    else: head+=1
print('   captions with a correction marker: %d   published: %d   DISCARDED: %d'%(tot,head,tail))
print('   @S17@ line 1371 published:',titl['S17'][1][:88])

print('\n#7 NON-DETERMINISM (wall clock in HEAD)')
print('   ged line 8       :',lines[7])
print('   file mtime local :',sh('stat','-c','%y',G).strip())
print('   build.py:285     :',[l.strip() for l in open('build.py',encoding='utf-8').read().split('\n')[284:285]])

print('\n--- PASSES ---')
nn=[v for l in lines for v in [re.sub(r'^\d+ (@[^@]+@ )?\w+ ?','',l)] if any(ord(c)>127 for c in v)]
print('   values not NFC:',sum(1 for v in nn if unicodedata.normalize('NFC',v)!=v),
      '| U+FFFD:',raw.decode('utf-8').count(chr(0xFFFD)),
      '| HTML entities:',len(re.findall(r'&#?\w+;',raw.decode('utf-8'))))
idm=json.load(open('record/idmap.json',encoding='utf-8'))['by_ahn']
bad=sum(1 for p in pj.values() for a in (p.get('ahn') or []) if idm.get(str(a))!=p['id'])
print('   idmap<->persons_joined ahn disagreements:',bad)
c=collections.Counter(fl.values()); print('   duplicate FILE across SOUR:',sum(1 for k,v in c.items() if v>1))
