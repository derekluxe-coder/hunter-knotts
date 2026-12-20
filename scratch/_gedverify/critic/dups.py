import json,re,collections,unicodedata
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
pjm={p['id']:p for p in pj}

blocks={};cur=None;order=[]
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);blocks[cur]=[];order.append(cur);continue
    if l.startswith('0 '): cur=None;continue
    if cur is not None: blocks[cur].append((i,l))
name={p:[l[7:] for i,l in b if l.startswith('1 NAME ')][0] for p,b in blocks.items()}

def norm(s):
    s=unicodedata.normalize('NFKD',s)
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=s.lower()
    s=re.sub(r'[^a-z ]',' ',s)
    return ' '.join(s.split())

print('*** A. byte-identical NAME lines ***')
c=collections.defaultdict(list)
for p,n in name.items(): c[n].append(p)
for n,ps in c.items():
    if len(ps)>1:
        print('  %r -> %s'%(n,ps))
        for p in ps:
            print('      %s ahn=%s facts=%s'%(p,pjm[p].get('ahn'),[l for i,l in blocks[p]]))
print()
print('*** B. same normalised name (accents/punct stripped) ***')
c2=collections.defaultdict(list)
for p,n in name.items(): c2[norm(n)].append(p)
for n,ps in sorted(c2.items()):
    if len(ps)>1:
        print('  %-45s -> %s'%(n,[(p,name[p],pjm[p].get('ahn')) for p in ps]))
print()
print('*** C. same surname + same given-initial + overlapping life dates ***')
def surn(v):
    m=re.search(r'/(.*)/',v); return norm(m.group(1)) if m else ''
def giv(v): return norm(re.sub(r'/.*/','',v))
cand=collections.defaultdict(list)
for p,v in name.items():
    s=surn(v); g=giv(v)
    if s and g: cand[(s,g.split()[0] if g.split() else '')].append(p)
for k,ps in sorted(cand.items()):
    if len(ps)>1:
        print('  %s -> %s'%(str(k),[(p,name[p],pjm[p].get('ahn')) for p in ps]))
