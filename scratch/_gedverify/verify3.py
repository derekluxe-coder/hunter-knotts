# -*- coding: utf-8 -*-
import json, re, io, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
G='record/hunter-knotts.ged'
lines=io.open(G,encoding='utf-8-sig').read().split('\n')
# parse records
recs={}; cur=None
for i,l in enumerate(lines,1):
    if l.startswith('0 @'):
        xid=l.split('@')[1]; cur=xid; recs[cur]={'line':i,'tag':l.split('@ ')[1] if '@ ' in l else '','lines':[]}
    elif cur is not None and l.startswith('1 '):
        recs[cur]['lines'].append((i,l))
indi={k:v for k,v in recs.items() if v['tag']=='INDI'}
fam={k:v for k,v in recs.items() if v['tag']=='FAM'}
print("INDI count:",len(indi)," FAM count:",len(fam))
# duplicate NAME
byname=collections.defaultdict(list)
for k,v in indi.items():
    for (ln,l) in v['lines']:
        if l.startswith('1 NAME '):
            byname[l[7:]].append((k,ln))
dups={n:v for n,v in byname.items() if len(v)>1}
print("exact-duplicate NAME strings:",len(dups))
for n,v in dups.items(): print("   ",repr(n),v)
# who is in a FAM
inFam=set()
for k,v in fam.items():
    for (ln,l) in v['lines']:
        m=re.search(r'@(P\d+)@',l)
        if m: inFam.add(m.group(1))
for pid in ['P0155','P0160','P0131','P0164','P0157','P0158','P0151','P0161']:
    v=indi.get(pid)
    if not v: print(pid,"NOT IN GED"); continue
    print(pid,"line",v['line'],"inFAM" if pid in inFam else "*** ORPHAN ***",
          [l for (_,l) in v['lines']])
