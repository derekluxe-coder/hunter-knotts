import json,re,html
src={s['id']:s for s in json.load(open('record/sources.json',encoding='utf-8'))}
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
cur=None;titl={};fl={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(S\d+)@ SOUR$',l)
    if m: cur=m.group(1);continue
    if l.startswith('0 '): cur=None;continue
    if cur and l.startswith('1 TITL '): titl[cur]=(i,l[7:])
    if cur and l.startswith('2 FILE '): fl[cur]=l[7:]

MARK=re.compile(r'\*\*\* *CORRECTED|CORRECTED \d|SUPERSED|IS NOT THE WILL|THIS IMAGE IS NOT|WITHDRAWN|RETRACT|WAS WRONG|CORRECTION',re.I)
tot=0;intail=0;inhead=0;rows=[]
for s,(i,t) in titl.items():
    f=fl.get(s); cap=(src.get(f) or {}).get('caption') or ''
    u=re.sub(r'[\r\n\t]+',' ',html.unescape(cap)).strip()
    m=MARK.search(u)
    if not m: continue
    tot+=1
    kept=t[:-1] if t.endswith('…') else t
    pos=m.start()
    if pos>=len(kept): intail+=1; rows.append((i,s,pos,len(u),m.group(0),kept[-70:]))
    else: inhead+=1
print('SOUR captions containing a correction/supersession marker :',tot)
print('   marker falls INSIDE the published 200-char TITL         :',inhead)
print('   marker falls in the DISCARDED tail (never published)    :',intail)
print()
for i,s,pos,ln,g,kept in sorted(rows):
    print('  ged line %4d @%-5s marker %r at char %d of %d caption chars' % (i,s+'@',g,pos,ln))
    print('        published ends: ...%s'%kept)
