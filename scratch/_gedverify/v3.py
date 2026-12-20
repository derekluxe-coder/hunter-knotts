import io,sys,re
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
g=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(g,1):
    if l.startswith('0 '):
        if cur: recs.append(cur)
        cur=[i,l,[]]
    elif cur: cur[2].append(l)
if cur: recs.append(cur)
indi=[r for r in recs if r[1].endswith(' INDI')]
print('INDI count',len(indi))
bare=[r for r in indi if len(r[2])==1 and r[2][0].startswith('1 NAME')]
print('bare INDI+NAME only:',len(bare))
for r in bare: print(' ',r[0],r[1],'|',r[2][0])
