import json,re
ged=open('record/hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()
titl=[(i+1,l[7:]) for i,l in enumerate(ged) if l.startswith('1 TITL ')]
print('TITL lines:',len(titl))
import collections
pat=re.compile(r'^CAPTURED\b|^CAPTURE\b|native resolution|route RT|^RECAPTURE',re.I)
hits=[(n,t) for n,t in titl if pat.search(t)]
print('capture-log-looking TITLs:',len(hits))
for n,t in hits[:12]: print(n,'|',t[:150])
print()
print('--- last 8 TITL ---')
for n,t in titl[-8:]: print(n,'|',t[:170])
print()
print('--- first 6 TITL ---')
for n,t in titl[:6]: print(n,'|',t[:170])
print()
lens=[len(t) for n,t in titl]
print('TITL len min/med/max', min(lens), sorted(lens)[len(lens)//2], max(lens))
print('truncated with ellipsis:',sum(1 for n,t in titl if t.endswith('…')))
