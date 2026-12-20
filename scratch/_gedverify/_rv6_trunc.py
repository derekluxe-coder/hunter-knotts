import json,re,collections
GED='scratch/_gedverify/_audited_59bd9eb.ged'
raw=open(GED,encoding='utf-8').read()
lines=raw.split('\n')
if lines and lines[-1]=='': lines.pop()
print('artifact lines',len(lines))

# tag tally level-1/2
tags=collections.Counter()
for L in lines:
    p=L.split(' ',2)
    if len(p)>=2: tags[p[1]]+=1
for t in ('CONC','CONT','REPO','PAGE','TEXT','AUTH','PUBL','TITL','OBJE','FILE','SOUR','NOTE','QUAY','REFN','RIN','ABBR'):
    print(f'  tag {t:5s} {tags.get(t,0)}')

# any line containing the literal substring CONT / CONC
for i,L in enumerate(lines,1):
    if 'CONT' in L or 'CONC' in L:
        print('SUBSTRING HIT line',i,':',L[:120])

titls=[(i,L[len('1 TITL '):]) for i,L in enumerate(lines,1) if L.startswith('1 TITL ')]
print('1 TITL lines:',len(titls))
ell=[(i,v) for i,v in titls if v.endswith('…')]
print('ending in U+2026 ellipsis:',len(ell))
print('ending in ASCII "..." :',sum(1 for i,v in titls if v.endswith('...')))
