# -*- coding: utf-8 -*-
import re,json,collections
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')[:-1]
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in pj}
# INDI blocks
blocks={};cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^0 (@[^@]+@) INDI$',l)
    if m: cur=m.group(1); blocks[cur]=[]
    elif l.startswith('0 '): cur=None
    elif cur: blocks[cur].append((i,l))
print('INDI blocks:',len(blocks))
order=[x.strip('@') for x in blocks]
print('emission order == persons_joined order:', order==[p['id'] for p in pj])
# name analysis
bad_surname=[]; namelines={}
for x,sub in blocks.items():
    i,l=[(i,l) for i,l in sub if l.startswith('1 NAME ')][0]
    v=l[7:]; namelines[x.strip('@')]=(i,v)
    parts=v.split('/')
    sur=parts[1] if len(parts)>=3 else ''
    if re.search(r'[0-9\(\)\[\]\?]|^(Sr\.?|Jr\.?)$|^(shepherd|Humprechtshausen|elder|Sterbebuch|sit|identified|surname|father|Living)$',sur) and sur!='Living':
        bad_surname.append((i,x,v,sur))
for t in sorted(bad_surname): print('SURNAME-SLOT:',t[0],t[1],repr(t[2]),'-> surname=',repr(t[3]))
print('count:',len(bad_surname))
# NAME_TEXT violations
viol=[(i,v) for pid,(i,v) in namelines.items() if re.search(r'[,0-9\(\)\[\]"“”’\?]',v)]
print('NAME_TEXT violating chars:',len(viol))
# SEX
sx={}
for x,sub in blocks.items():
    s=[l[6:] for i,l in sub if l.startswith('1 SEX ')]
    sx[x.strip('@')]=s[0] if s else None
print('SEX tally:',collections.Counter(sx.values()))
print('P0130:',namelines.get('P0130'),sx.get('P0130'),' P0157:',namelines.get('P0157'),sx.get('P0157'))
# marriages
ev=json.load(open('record/events.json',encoding='utf-8'))
mar=[e for e in ev if e.get('type')=='marriage']
print('marriage events:',len(mar),'with date:',sum(1 for e in mar if e.get('date')))
print('persons with marriage fact:',sum(1 for p in pj if p.get('marriage')))
print('MARR tags in ged:',sum(1 for l in lines if re.match(r'^\d+ MARR',l)))
# events coverage
eids=set()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('event_id'): eids.add(f['event_id'])
print('events total:',len(ev),'reachable via emitted facts:',len(eids))
print('event types unrepresented:',collections.Counter(e.get('type') for e in ev if e.get('id') not in eids).most_common(12))
# person-document links
links=sum(len(p.get('source_ids') or []) for p in pj)
print('person-document links in record:',links)
cited=collections.Counter()
for x,sub in blocks.items():
    n=sum(1 for i,l in sub if l.startswith('2 SOUR '))
    cited[x.strip('@')]=n
print('INDI with >=1 citation:',sum(1 for v in cited.values() if v),'of',len(cited))
sourced=[p['id'] for p in pj if p.get('source_ids')]
print('persons with source_ids:',len(sourced),'of those with 0 citations in ged:',sum(1 for p in sourced if cited[p]==0))
# confidence
fc=collections.Counter()
for p in pj:
    for k in ('birth','death','burial'):
        f=p.get(k)
        if f and f.get('date'): fc[f.get('confidence')]+=1
print('emitted-fact confidence:',dict(fc))
