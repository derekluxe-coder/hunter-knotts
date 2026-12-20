import re, collections, sys
p='record/hunter-knotts.ged'
lines=open(p,encoding='utf-8-sig').read().split('\n')
if lines and lines[-1]=='': lines.pop()
print('parsed lines:',len(lines))
rec=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^(\d+) (.*)$',l)
    if not m: print('UNPARSEABLE',i,repr(l)); continue
    rec.append((i,int(m.group(1)),m.group(2)))

# find every OBJE at any level, classify pointer vs embedded, and dump its full substructure
objs=[]
for idx,(ln,lv,rest) in enumerate(rec):
    tag=rest.split(' ')[0]
    if tag!='OBJE': continue
    # gather children (any deeper level until level<=lv)
    kids=[]
    for ln2,lv2,rest2 in rec[idx+1:]:
        if lv2<=lv: break
        kids.append((ln2,lv2,rest2))
    objs.append((ln,lv,rest,kids))

print('total OBJE tags (any level):',len(objs))
byform=collections.Counter()
shapes=collections.Counter()
lvls=collections.Counter()
ptr=0
noform=[]
for ln,lv,rest,kids in objs:
    lvls[lv]+=1
    if re.match(r'^OBJE @[^@]+@$',rest): ptr+=1; shapes['POINTER']+=1; continue
    shape=tuple((k[1]-lv,k[2].split(' ')[0]) for k in kids)
    shapes[shape]+=1
    has_form=any(k[2].split(' ')[0]=='FORM' for k in kids)
    if not has_form: noform.append(ln)
print('OBJE levels:',dict(lvls))
print('pointer-form OBJE:',ptr)
for s,c in shapes.most_common(): print('  shape',s,'->',c)
print('embedded OBJE lacking FORM child:',len(noform))
print('  first/last line numbers:',noform[:3],'...',noform[-3:] if noform else None)
# FORM anywhere
print('ALL FORM lines:',[(ln,rest) for ln,lv,rest in rec if rest.split(' ')[0]=='FORM'])
print('ALL MEDI lines:',[(ln,rest) for ln,lv,rest in rec if rest.split(' ')[0]=='MEDI'])
# level-0 OBJE records
print('level-0 OBJE records:',[(ln,rest) for ln,lv,rest in rec if lv==0 and 'OBJE' in rest])
# extensions in FILE
ext=collections.Counter()
for ln,lv,rest in rec:
    if rest.startswith('FILE '):
        v=rest[5:]
        ext[v.rsplit('.',1)[-1].lower() if '.' in v else '(none)']+=1
print('FILE extensions:',dict(ext))
