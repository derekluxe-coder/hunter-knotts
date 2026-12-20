import json,re,collections
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
neg=json.load(open('record/negatives.json',encoding='utf-8'))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
by_ahn={int(k):v for k,v in idmap['by_ahn'].items()}
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
blocks={};cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);blocks[cur]=[];continue
    if l.startswith('0 '): cur=None;continue
    if cur is not None: blocks[cur].append((i,l))

print('negatives:',len(neg))
print('result kinds:')
for r,n in collections.Counter(str(x.get('result'))[:60] for x in neg).most_common(12): print('   %-62s %d'%(r,n))

# negatives that name a NOT FOUND and whose subject the ged gives a fact of the same kind
KEY=re.compile(r'NOT FOUND|NEGATIVE|no record|not present|absent|NOT ON|no entry|does not appear',re.I)
hits=0
for x in neg:
    a=x.get('ahn')
    if a is None: continue
    pid=by_ahn.get(int(a))
    if not pid or pid not in blocks: continue
    t=(x.get('text') or '')+' '+str(x.get('result') or '')
    if not KEY.search(t): continue
    facts=[(i,l) for i,l in blocks[pid] if re.match(r'^1 (BIRT|DEAT|BURI)$|^2 (DATE|PLAC) ',l)]
    if not facts: continue
    hits+=1
    print('='*100)
    print('ahn %s -> %s %r'%(a,pid,pj[pid]['name']))
    print('RESULT:',str(x.get('result'))[:200])
    print('TEXT:',t[:500].replace('\n',' '))
    print('GED:')
    for i,l in blocks[pid]: print('   %5d| %s'%(i,l))
print('\nnegatives with a NOT-FOUND phrase on a person the ged gives dated facts:',hits)
