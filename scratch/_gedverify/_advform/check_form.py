import re,sys,collections
p=sys.argv[1]
lines=open(p,encoding='utf-8-sig').read().split('\n')
stack={}
objes=[]           # (lineno, parent_tag_path)
cur=None
path=[]
recs=collections.Counter()
for i,raw in enumerate(lines,1):
    if not raw.strip(): continue
    m=re.match(r'^(\d+) (?:(@[^@]+@) )?(\w+)(?: (.*))?$',raw)
    if not m:
        print('UNPARSEABLE',i,repr(raw)); continue
    lvl=int(m.group(1)); tag=m.group(3)
    path=path[:lvl]+[tag]
    if lvl==0: recs[tag]+=1
    if tag=='OBJE':
        objes.append((i,lvl,'/'.join(path)))
# for each OBJE find children
def children(start_line, lvl):
    out=[]
    for j in range(start_line, len(lines)):
        raw=lines[j]
        if not raw.strip(): continue
        m=re.match(r'^(\d+) ',raw)
        l=int(m.group(1))
        if l<=lvl: break
        out.append((j+1,l,raw))
    return out
bad=0; total=0; form_ok=0
for (ln,lvl,pth) in objes:
    total+=1
    kids=children(ln,lvl)
    tags=[re.match(r'^\d+ (\w+)',k[2]).group(1) for k in kids]
    has_form=any(t=='FORM' for t in tags)
    nfile=sum(1 for t in tags if t=='FILE')
    if not has_form: bad+=1
    else: form_ok+=1
print('record type counts:',dict(recs))
print('total OBJE structures:',total)
print('OBJE structures with NO FORM anywhere beneath:',bad)
print('OBJE structures WITH a FORM:',form_ok)
print('distinct OBJE paths:',set(p for _,_,p in objes))
print('example first 3:',objes[:3])
