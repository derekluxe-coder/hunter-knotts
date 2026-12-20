import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
E=json.load(open('record/events.json',encoding='utf-8'))
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
print("persons_joined n=",len(P))
tier=collections.Counter(); per={}
for p in P:
    if p.get('living'): tier['living->U']+=1; per[p['id']]=('living','U'); continue
    s=None; t=None
    if p['ahn'] and p['ahn'][0]>1: s="M" if p['ahn'][0]%2==0 else "F"; t='1-parity'
    elif p['ahn']==[1]: s="M"; t='1-parity(ahn1)'
    if s is None:
        for e in E:
            if e.get('type')!='parentage': continue
            pr=e.get('parents') or []
            if len(pr)==2:
                if pr[0]==p['name']: s='M'; t='2-parentage'; break
                if pr[1]==p['name']: s='F'; t='2-parentage'; break
    if s is None and ("née" in p['name'] or "nee " in p['name']): s='F'; t='3-nee'
    if s is None:
        g=p['name'].split(',')[0].split()[-1] if p['name'] else ''
        for e in E:
            q=e.get('quote') or ''
            if g and g not in q: continue
            seg=q[max(0,q.find(g)-70):q.find(g)+40]
            if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",seg,re.I): s='M'; t='4-register'; break
            if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",seg,re.I) or re.search(g+r"in\b",q): s='F'; t='4-register'; break
    tier[t or 'none(no SEX emitted)']+=1
    per[p['id']]=(t,s)
for k,v in sorted(tier.items()): print(f"  {k:26s} {v}")
print("total",sum(tier.values()))
# cross-check against the actual ged
emitted={}
cur=None
for l in G:
    if l.startswith('0 @') and l.endswith(' INDI'): cur=l.split('@')[1]
    elif l.startswith('0 '): cur=None
    elif cur and l.startswith('1 SEX'): emitted[cur]=l.split()[2]
print("SEX emitted in ged:",len(emitted))
mismatch=[(i,per.get(i),emitted.get(i)) for i in set(per)|set(emitted) if (per.get(i,(None,None))[1])!=emitted.get(i)]
print("recompute vs file mismatches:",len(mismatch), mismatch[:5])
json.dump({k:v for k,v in per.items()},open('scratch/_gedverify/_rebut_tiers.json','w'),indent=0)
