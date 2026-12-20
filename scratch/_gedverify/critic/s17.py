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
for s in ('S17','S18'):
    i,t=titl[s]; f=fl[s]
    cap=src[f]['caption']
    # build.py: html.unescape happens at load; then collapse ws; then cut at 200
    u=re.sub(r'[\r\n\t]+',' ',html.unescape(cap)).strip()
    rebuilt=u[:200].rsplit(' ',1)[0]+'…' if len(u)>200 else u
    print('='*100)
    print('@%s@  ged line %d   FILE=%s'%(s,i,f))
    print('  caption length (unescaped):',len(u))
    print('  emitted TITL == rebuilt from record?',t==rebuilt)
    print('\n  PUBLISHED TITL (%d chars):\n    %s'%(len(t),t))
    print('\n  DISCARDED TAIL (%d chars):\n    %s'%(len(u)-len(t)+1,u[len(t)-1:][:700]))
