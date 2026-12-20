import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
E=json.load(open('record/events.json',encoding='utf-8'))
print('persons_joined',len(P))
tier=collections.Counter(); per={}
for p in P:
    if p.get('living'):
        tier['living-U']+=1; per[p['id']]=('living','U'); continue
    _sex=None; t=None
    if p['ahn'] and p['ahn'][0]>1:
        _sex="M" if p['ahn'][0]%2==0 else "F"; t='1-parity'
    elif p['ahn']==[1]:
        _sex="M"; t='1-parity(ahn1)'
    if _sex is None:
        for _e in E:
            if _e.get('type')!='parentage': continue
            _pr=_e.get('parents') or []
            if len(_pr)==2:
                if _pr[0]==p['name']: _sex='M'; t='2-parentage'; break
                if _pr[1]==p['name']: _sex='F'; t='2-parentage'; break
    if _sex is None and ("née" in p['name'] or "nee " in p['name']):
        _sex='F'; t='3-nee'
    if _sex is None:
        _given=p['name'].split(',')[0].split()[-1] if p['name'] else ''
        for _e in E:
            _q=_e.get('quote') or ''
            if _given and _given not in _q: continue
            _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I):
                _sex='M'; t='4-register'; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) \
               or re.search(_given+r"in\b",_q):
                _sex='F'; t='4-register'; break
    tier[t or 'none']+=1
    per[p['id']]=(t or 'none',_sex)
for k,v in sorted(tier.items()): print(f'{k:18} {v}')
print('total emitted SEX (non-None):', sum(v for k,v in tier.items() if k!='none'))
# cross-check against the .ged
L=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
ged={}
cur=None
for l in L:
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1); continue
    if l.startswith('0 '): cur=None
    if cur and l.startswith('1 SEX '): ged[cur]=l.split()[2]
mis=[(i,per.get(i),ged.get(i)) for i in per if per[i][1]!=ged.get(i)]
print('mismatch recomputed-vs-ged:',len(mis)); print(mis[:10])
parity=[i for i in per if per[i][0].startswith('1-parity')]
print('parity count',len(parity),'pct of 150 = %.1f%%'%(100*len(parity)/150))
