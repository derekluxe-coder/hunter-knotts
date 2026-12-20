import json,re,collections
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
# 1. SEX line count, values, and level-2 children
sexlines=[(i+1,l) for i,l in enumerate(G) if l.startswith('1 SEX')]
print("1 SEX lines:",len(sexlines))
print("values:",collections.Counter(l.split()[2] for _,l in sexlines))
withchild=[]
for ln,l in sexlines:
    nxt=G[ln] if ln<len(G) else ''
    if nxt[:1]=='2': withchild.append((ln,l,nxt))
print("SEX lines followed by a level-2 subordinate:",len(withchild))
# 2. any level-1 SOUR under INDI (record-level citation)?
cur=None; lvl1sour=0; indi=0
for l in G:
    if l.startswith('0 ') and l.endswith(' INDI'): cur='INDI'; indi+=1
    elif l.startswith('0 '): cur=None
    if cur=='INDI' and l.startswith('1 SOUR'): lvl1sour+=1
print("INDI records:",indi," level-1 SOUR inside INDI:",lvl1sour)
# 3. persons.json / events.json keys
P=json.load(open('record/persons.json',encoding='utf-8'))
E=json.load(open('record/events.json',encoding='utf-8'))
pk=sorted({k for p in P for k in p}); ek=sorted({k for e in E for k in e})
print("persons.json n=",len(P),"keys:",pk)
print("events.json  n=",len(E),"keys:",ek)
print("sex/gender key in persons:",[k for k in pk if 'sex' in k.lower() or 'gend' in k.lower()] or 'NONE')
print("sex/gender key in events :",[k for k in ek if 'sex' in k.lower() or 'gend' in k.lower()] or 'NONE')
