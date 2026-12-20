import json,re,html
GED='scratch/_gedverify/audited.ged'
L=open(GED,encoding='utf-8').read().split('\n')
S=json.load(open('record/sources.json',encoding='utf-8'))
by={s['id']:s for s in S}
recs=[]
i=0
while i<len(L):
    m=re.match(r'^0 @S(\d+)@ SOUR$',L[i])
    if m:
        t=f=None
        j=i+1
        while j<len(L) and not L[j].startswith('0 '):
            if L[j].startswith('1 TITL '): t=L[j][7:]
            if L[j].startswith('2 FILE '): f=L[j][7:]
            j+=1
        recs.append((int(m.group(1)),i+1,t,f))
        i=j
    else: i+=1
print('SOUR recs parsed:',len(recs))
# does TITL == html-unescaped caption, collapsed?
coll=lambda s: re.sub(r'[\r\n\t]+',' ',s).strip()
eq=neq=nocap=0
diffs=[]
for n,ln,t,f in recs:
    s=by.get(f)
    if s is None: nocap+=1; continue
    cap=coll(html.unescape(s.get('caption') or s['id']))
    if t==cap: eq+=1
    else:
        neq+=1; diffs.append((n,ln,cap,t))
print('TITL exactly == collapsed html-unescaped caption :',eq)
print('TITL differs from caption                        :',neq)
print('FILE not found in sources.json                   :',nocap)
for d in diffs[:5]:
    print(' S%d line %d'%(d[0],d[1])); print('   cap:',d[2][:160]); print('   ttl:',d[3][:160])
print()
# how many TITLs look like capture-log prose
cap_log=[ (n,ln,t) for n,ln,t in [(r[0],r[1],r[2]) for r in recs] if t and t.startswith('CAPTURED ')]
print('TITL starting "CAPTURED " :',len(cap_log))
import collections
print('TITL containing "under route RT":',sum(1 for r in recs if r[2] and 'under route RT' in r[2]))
print('TITL containing "native resolution":',sum(1 for r in recs if r[2] and 'native resolution' in r[2]))
for n,ln,t in cap_log[:6]:
    print('  S%d line %d: %s'%(n,ln,t[:120]))
