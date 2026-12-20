import json,re,html,collections
src={s['id']:s for s in json.load(open('record/sources.json',encoding='utf-8'))}
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
cur=None;titl={};fl={};cited=collections.Counter();owner={}
p=None
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m: cur=m.group(1);continue
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: p=m.group(1);cur=None;continue
    if l.startswith('0 '): cur=None;p=None;continue
    if cur and l.startswith('1 TITL '): titl[cur]=(i,l[7:])
    if cur and l.startswith('2 FILE '): fl[cur]=l[7:]
    m=re.match(r'^2 SOUR @(S\d+)@$',l)
    if m and p: cited[m.group(1)]+=1; owner.setdefault(m.group(1),[]).append(p)

CAV=re.compile(r'THIS IMAGE IS NOT|NOT THE WILL|CORRECTED|NEGATIVE|LEAD ONLY|NOT FOUND|cannot be resolved|CANNOT BE RESOLVED|not settled|unresolved|PROBABLE|do not merge|DIFFERENT WOMAN|different man|superseded|withdraw|illegible|no human eye|uncontrolled',re.I)
hits=[]
for s,(i,t) in titl.items():
    if not t.endswith('…'): continue
    f=fl.get(s); cap=(src.get(f) or {}).get('caption') or ''
    u=re.sub(r'[\r\n\t]+',' ',html.unescape(cap)).strip()
    kept=t[:-1]; tail=u[len(kept):]
    if CAV.search(tail) and not CAV.search(kept):
        hits.append((s,i,cited[s],kept,tail))
hits.sort(key=lambda x:-x[2])
print('truncated TITLs dropping a STRONG caveat:',len(hits))
print('  of those, CITED by at least one person:',sum(1 for h in hits if h[2]>0))
for s,i,n,kept,tail in hits[:10]:
    print('='*100)
    print('@%s@ ged line %d   cited %d times by %s'%(s,i,n,sorted(set(owner.get(s,[])))[:6]))
    print('  PUBLISHED TAIL: ...%s'%kept[-130:])
    print('  DISCARDED     : %s'%tail[:330].replace('\n',' '))
