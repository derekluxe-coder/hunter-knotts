import json,re,collections,sys
GED='scratch/_gedverify/audited.ged'   # md5 59bd9ebfb89e7b91d13b134158836534
L=open(GED,encoding='utf-8').read().split('\n')
S=json.load(open('record/sources.json',encoding='utf-8'))
print('ged lines:',len(L)-1 if L[-1]=='' else len(L),'| sources.json records:',len(S))
for f in ('citation','repository','transcription','caption'):
    n=sum(1 for s in S if (s.get(f) or '').strip())
    print('  non-empty %-14s : %d/%d'%(f,n,len(S)))
print()
for tag in ('AUTH','PUBL','REPO','TEXT','ABBR','NOTE','PAGE','QUAY','DATA','RIN','_APID','REFN','EVEN'):
    hits=[(i+1,l) for i,l in enumerate(L) if re.match(r'^\d+ '+tag+r'\b',l)]
    print('  tag %-6s anywhere at any level: %d'%(tag,len(hits)), hits[:2])
