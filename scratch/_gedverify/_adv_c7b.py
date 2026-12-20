import json,re,html,collections
GED='scratch/_gedverify/audited.ged'
L=open(GED,encoding='utf-8').read().split('\n')
S=json.load(open('record/sources.json',encoding='utf-8'))
by={s['id']:s for s in S}
titl=[(i+1,l[7:]) for i,l in enumerate(L) if l.startswith('1 TITL ')]
file=[(i+1,l[7:]) for i,l in enumerate(L) if l.startswith('2 FILE ')]
print('TITL lines:',len(titl),' FILE lines:',len(file))
print()
print('--- the cited line 2499 and its record ---')
for i in range(2495,2503):
    print(i+1,'|',L[i][:200])
