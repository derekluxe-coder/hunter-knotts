import json,re
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
src={s['id']:s for s in json.load(open('record/sources.json',encoding='utf-8'))}
cur=None;titl={};file={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m: cur=m.group(1);continue
    if l.startswith('0 '): cur=None;continue
    if cur and l.startswith('1 TITL '): titl[cur]=(i,l[7:])
    if cur and l.startswith('2 FILE '): file[cur]=l[7:]

# CAVEAT words that appear ONLY in the discarded tail
CAV=re.compile(r'\bNOT\b|\bno\b|never|fail|unread|unverif|cannot|could not|uncontrolled|disagree|disput|unresolved|wrong|illegible|unclear|doubt|superseded|withdraw|PROBABLE|NEGATIVE|does not|did not|no human eye',re.I)
hits=[]
for s,(i,t) in titl.items():
    f=file.get(s); cap=(src.get(f) or {}).get('caption') or ''
    if not cap or not t.endswith('…'): continue
    kept=t[:-1]
    tail=cap[len(kept):] if cap.startswith(kept) else cap[len(kept):]
    if CAV.search(tail) and not CAV.search(kept):
        hits.append((i,s,kept,tail))
print('*** truncated TITLs whose DISCARDED tail contains a caveat the kept text does not ***',len(hits))
for i,s,kept,tail in hits[:8]:
    print('='*100)
    print('line %d  @%s@'%(i,s))
    print('  PUBLISHED : %s'%kept[-150:])
    print('  DISCARDED : %s'%tail[:420].replace('\n',' '))
print('\ntotal truncated TITL:',sum(1 for s,(i,t) in titl.items() if t.endswith('…')))
