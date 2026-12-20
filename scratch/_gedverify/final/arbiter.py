# -*- coding: utf-8 -*-
import re, json, collections, os, hashlib
P='record/hunter-knotts.ged'
raw=open(P,'rb').read()
txt=raw.decode('utf-8')
lines=txt.split('\n')
assert lines[-1]=='' , repr(lines[-1])
lines=lines[:-1]
print('physical lines (LF-terminated):',len(lines))

GEDLINE=re.compile(r'^(0|[1-9]\d*) (?:(@[A-Za-z0-9][^@\x00-\x1f]*@) )?([A-Za-z_][A-Za-z0-9_]{0,30})(?: (.*))?$')
bad=[]
recs=collections.Counter(); tags=collections.Counter()
lvl0=[]
parsed=[]
for i,l in enumerate(lines,1):
    m=GEDLINE.match(l)
    if not m: bad.append((i,l)); parsed.append(None); continue
    lv,xr,tg,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    parsed.append((lv,xr,tg,val))
    tags[(lv,tg)]+=1
    if lv==0: lvl0.append((i,xr,tg)); recs[tg]+=1
print('unparseable gedcom_line:',len(bad), bad[:5])
print('level-0 record tally:',dict(recs))
print('first record:',lvl0[0],'last record:',lvl0[-1])
# level skips
skips=[]
prev=None
for i,p in enumerate(parsed,1):
    if p is None: continue
    if prev is not None and p[0]>prev+1: skips.append((i,lines[i-1]))
    prev=p[0]
print('level skips:',len(skips))
# line length
mx=max((len(l),i) for i,l in enumerate(lines,1))
mxb=max((len(l.encode('utf-8')),i) for i,l in enumerate(lines,1))
print('longest line chars:',mx,'bytes:',mxb,'over255:',sum(1 for l in lines if len(l.encode())>255))
# tags of interest
T=collections.Counter(t for p in parsed if p for t in [p[2]])
print('tag totals:',dict(sorted(T.items())))
