# -*- coding: utf-8 -*-
import re,json,collections,os
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')[:-1]
# parse into records
recs=[];cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^(\d+) (?:(@[^@]+@) )?([A-Z_]+)(?: (.*))?$',l)
    lv,xr,tg,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    if lv==0:
        cur={'line':i,'xref':xr,'tag':tg,'subs':[]}; recs.append(cur)
    else:
        cur['subs'].append((i,lv,tg,val))
byx={r['xref']:r for r in recs if r['xref']}
print('records:',collections.Counter(r['tag'] for r in recs))
# pointers
ptr=[];dang=[]
for r in recs:
    for (i,lv,tg,val) in r['subs']:
        if val and re.fullmatch(r'@[^@]+@',val):
            ptr.append((r,tg,val))
            if val not in byx: dang.append((i,tg,val))
print('pointer lines:',len(ptr),'dangling:',len(dang))
# type agreement
mis=[(t,v,byx[v]['tag']) for r,t,v in ptr if byx.get(v) and ((t in('FAMC','FAMS') and byx[v]['tag']!='FAM') or (t in('HUSB','WIFE','CHIL') and byx[v]['tag']!='INDI') or (t=='SOUR' and byx[v]['tag']!='SOUR') or (t=='SUBM' and byx[v]['tag']!='SUBM'))]
print('pointer type mismatches:',len(mis))
# reciprocity
fam={r['xref']:r for r in recs if r['tag']=='FAM'}
ind={r['xref']:r for r in recs if r['tag']=='INDI'}
def subs(r,tag): return [v for (i,lv,t,v) in r['subs'] if t==tag and lv==1]
err=0
for fx,f in fam.items():
    for sp in subs(f,'HUSB')+subs(f,'WIFE'):
        if fx not in subs(ind[sp],'FAMS'): err+=1
    for c in subs(f,'CHIL'):
        if fx not in subs(ind[c],'FAMC'): err+=1
for ix,p in ind.items():
    for fx in subs(p,'FAMS'):
        if ix not in subs(fam[fx],'HUSB')+subs(fam[fx],'WIFE'): err+=1
    for fx in subs(p,'FAMC'):
        if ix not in subs(fam[fx],'CHIL'): err+=1
print('reciprocity errors:',err)
# cycles
par={}
for fx,f in fam.items():
    sp=subs(f,'HUSB')+subs(f,'WIFE')
    for c in subs(f,'CHIL'): par.setdefault(c,[]).extend(sp)
def cyc(n,seen):
    if n in seen: return True
    seen=seen|{n}
    return any(cyc(p,seen) for p in par.get(n,[]))
print('ancestor cycles:',sum(1 for i in ind if cyc(i,frozenset())))
# absent tags
alltags=set(t for r in recs for (i,lv,t,v) in r['subs'])|set(r['tag'] for r in recs)
for t in ['MARR','DIV','CHR','BAPM','RESI','OCCU','IMMI','EMIG','CENS','PROB','NOTE','QUAY','REPO','PAGE','TEXT','AUTH','PUBL','EVEN','ASSO','REFN','CONC','CONT','RESN','GIVN','SURN','NICK','NSFX','NPFX','SPFX','TYPE','MEDI','ALIA','RIN','CHAN']:
    assert t not in alltags or t in alltags
print('tags present in file:',sorted(alltags))
print('ABSENT of interest:',[t for t in ['MARR','DIV','CHR','BAPM','RESI','OCCU','IMMI','EMIG','CENS','PROB','NOTE','QUAY','REPO','PAGE','TEXT','AUTH','PUBL','EVEN','ASSO','REFN','CONC','CONT','RESN','GIVN','SURN','NICK','NSFX','TYPE','MEDI'] if t not in alltags])
# citations
cites=[(i,v) for r in recs for (i,lv,t,v) in r['subs'] if t=='SOUR' and lv==2]
print('level-2 SOUR citations:',len(cites),'distinct targets:',len(set(v for i,v in cites)))
src={r['xref'] for r in recs if r['tag']=='SOUR'}
print('SOUR records:',len(src),'orphan SOUR:',len(src-set(v for i,v in cites)))
# citation placement
place=collections.Counter()
for r in recs:
    ctx=None
    for (i,lv,t,v) in r['subs']:
        if lv==1: ctx=t
        if lv==2 and t=='SOUR': place[ctx]+=1
print('citation placement:',dict(place))
# unreferenced xrefs
refd=set(v for r,t,v in ptr)
print('total xrefs:',len(byx),'unreferenced:',len(set(byx)-refd))
print('unreferenced INDI:',len([x for x in set(byx)-refd if byx[x]['tag']=='INDI']))
# FAM contents
famtags=collections.Counter(t for f in fam.values() for (i,lv,t,v) in f['subs'])
print('FAM subtags:',dict(famtags))
