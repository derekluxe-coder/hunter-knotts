# -*- coding: utf-8 -*-
import re,json,collections,os
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')[:-1]
S=json.load(open('record/sources.json',encoding='utf-8'))
byid={s['id']:s for s in S}
# walk SOUR records
recs=[];cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^(\d+) (?:(@[^@]+@) )?([A-Z_]+)(?: (.*))?$',l)
    lv,xr,tg,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    if lv==0: cur={'line':i,'xref':xr,'tag':tg,'subs':[]}; recs.append(cur)
    else: cur['subs'].append((i,lv,tg,val))
so=[r for r in recs if r['tag']=='SOUR']
trunc=0; lost=0; worst=(0,None); titls={}
fileln={}
for r in so:
    t=[v for (i,lv,tg,v) in r['subs'] if tg=='TITL'][0]
    f=[(i,v) for (i,lv,tg,v) in r['subs'] if tg=='FILE'][0]
    fileln[r['xref']]=f
    titls.setdefault(t,[]).append(r['xref'])
    if t.endswith('…'):
        trunc+=1
        cap=re.sub(r'[\r\n\t]+',' ',(byid[f[1]].get('caption') or f[1])).strip()
        d=len(cap)-len(t)
        lost+=d
        if d>worst[0]: worst=(d,f[1],len(cap),len(t))
print('SOUR records:',len(so))
print('truncated TITL (ends U+2026):',trunc,'chars discarded:',lost,'worst:',worst)
print('max TITL len:',max(len(t) for t in titls))
dup=[(t[:60],v) for t,v in titls.items() if len(v)>1]
print('duplicate TITL texts:',len(dup),dup)
# media resolution
bases=['record','out','deploy/main/record','deploy/share/record','deploy/main','deploy/share','.']
vals=[v for (i,v) in fileln.values()]
for b in bases:
    print(' base',b,'resolve',sum(1 for v in vals if os.path.exists(os.path.join(b,v))),'/',len(vals))
nonpath=[v for v in vals if not v.startswith('media/')]
print('non-path FILE values:',len(nonpath))
missing=[v for v in vals if v.startswith('media/') and not any(os.path.exists(os.path.join(b,v)) for b in bases)]
print('media/ paths missing everywhere:',len(missing),missing[:6])
