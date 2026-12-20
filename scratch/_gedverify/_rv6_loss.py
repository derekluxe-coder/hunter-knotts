import json,re
GED='scratch/_gedverify/_audited_59bd9eb.ged'
lines=open(GED,encoding='utf-8').read().split('\n')
srcs=json.load(open('record/sources.json',encoding='utf-8'))
by_id={s['id']:s for s in srcs}

# pair each SOUR record: 0 @Sn@ SOUR / 1 TITL .. / 1 OBJE / 2 FILE <id>
recs=[]
i=0
while i<len(lines):
    if re.match(r'^0 @S\d+@ SOUR$',lines[i]):
        xref=lines[i].split()[1]
        titl=lines[i+1][len('1 TITL '):] if lines[i+1].startswith('1 TITL ') else None
        fil=lines[i+3][len('2 FILE '):] if lines[i+3].startswith('2 FILE ') else None
        sub=[]
        j=i+1
        while j<len(lines) and not lines[j].startswith('0 '):
            sub.append(lines[j].split(' ',2)[1]); j+=1
        recs.append((xref,titl,fil,tuple(sub)))
        i=j
    else: i+=1
print('SOUR records parsed:',len(recs))
import collections
print('substructure shapes:',collections.Counter(s for _,_,_,s in recs))

tot=0; det=[]
for xref,titl,fil,_ in recs:
    s=by_id.get(fil)
    if s is None: print('!! no json for',fil); continue
    cap=re.sub(r'[\r\n\t]+',' ',(s.get('caption') or s['id'])).strip()
    loss=len(cap)-len(titl)
    if loss>0: tot+=loss; det.append((loss,len(cap),len(titl),fil))
det.sort(reverse=True)
print('TITL shorter than caption:',len(det))
print('TOTAL caption chars discarded:',tot)
for d in det[:3]: print('  loss %d  caption %d  titl %d  %s'%d)

# other dropped fields, restricted to the 299 emitted ids
emit={f for _,_,f,_ in recs}
def chars(k):
    n=0;c=0
    for f in emit:
        v=by_id[f].get(k)
        if isinstance(v,str) and v.strip(): n+=1;c+=len(v)
    return n,c
for k in ('citation','transcription','repository','verified_against_image'):
    n,c=chars(k); print(f'  {k:24s} present {n:3d}  chars {c}')
