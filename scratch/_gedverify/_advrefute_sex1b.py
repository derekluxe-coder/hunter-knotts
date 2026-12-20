# -*- coding: utf-8 -*-
import re, io, sys, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
G=[l for l in open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')]

print("=== SPEC-LENS A: is '1 SEX M' grammatically legal in 5.5.1? ===")
vals=collections.Counter(l.split(' ',2)[2] for l in G if l.startswith('1 SEX '))
print("  distinct SEX values in file:", dict(vals), " (5.5.1 SEX_VALUE := [M|F|U])")
# cardinality: max 1 SEX per INDI, and SEX must sit at level 1 inside an INDI
cur=None; per=collections.Counter(); bad=[]
for i,l in enumerate(G,1):
    if l.startswith('0 @') and l.endswith(' INDI'): cur=l.split()[1]
    elif l.startswith('0 '): cur=None
    if l.startswith('1 SEX'):
        if cur is None: bad.append((i,l,'SEX outside INDI'))
        else: per[cur]+=1
print("  INDI with >1 SEX:", [k for k,v in per.items() if v>1], " SEX outside INDI:", bad)
print("  -> no 5.5.1 grammar violation; the finding does NOT claim one (kind=semantic)")

print("\n=== SPEC-LENS B: any structural contradiction (SEX M used as WIFE)? ===")
for tgt in ('@P0130@','@P0157@'):
    hits=[(i,l) for i,l in enumerate(G,1) if tgt in l]
    print(f"  every line mentioning {tgt}:")
    for i,l in hits: print(f"    {i:5d}| {l}")

print("\n=== C: all four published copies still carry the defect ===")
import hashlib
for f in ('record/hunter-knotts.ged','out/hunter-knotts.ged',
          'deploy/main/record/hunter-knotts.ged','deploy/share/record/hunter-knotts.ged'):
    b=open(f,'rb').read()
    t=open(f,encoding='utf-8').read().split('\n')
    k=[n for n,l in enumerate(t,1) if l=='0 @P0130@ INDI'][0]
    print(f"  {hashlib.md5(b).hexdigest()}  {f}  line {k+2} = {t[k+1]!r}")
