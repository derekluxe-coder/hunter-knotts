import json,re
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
ev={e['event_id']:e for e in json.load(open('record/events.json',encoding='utf-8'))}

CEM=re.compile(r'cemeter|graveyard|memorial park|gardens of memory|burial ground|churchyard|\bI\.O\.O\.F\b|mausoleum',re.I)
cur=None;tag=None;rec={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);tag=None;continue
    if l.startswith('0 '): cur=None;tag=None;continue
    if cur and re.match(r'^1 (BIRT|DEAT|BURI)$',l): tag=l[2:];continue
    if cur and l.startswith('1 '): tag=None;continue
    if cur and tag and l.startswith('2 PLAC '): rec[(cur,tag)]=(i,l[7:])

print('*** DEAT whose PLAC names a cemetery ***')
n=0
for (pid,tg),(i,v) in sorted(rec.items()):
    if tg=='DEAT' and CEM.search(v):
        n+=1
        b=rec.get((pid,'BURI'))
        d=pj[pid].get('death') or {}
        print('  line %4d  %s %-28s DEAT PLAC=%r'%(i,pid,pj[pid]['name'][:28],v))
        print('             record death.place=%r  event=%s'%(d.get('place'),d.get('event_id')))
        e=ev.get(d.get('event_id') or '')
        if e: print('             event quote: %s'%str(e.get('quote'))[:220].replace('\n',' '))
        print('             ged BURI PLAC = %s'%(repr(b[1]) if b else 'NONE'))
print('  total:',n)

print('\n*** BIRT whose PLAC names a cemetery ***')
print('  ',[ (i,pid,v) for (pid,tg),(i,v) in rec.items() if tg=='BIRT' and CEM.search(v)])

print('\n*** DEAT PLAC identical to BURI PLAC (same person) ***')
same=[(pid,rec[(pid,'DEAT')],rec[(pid,'BURI')]) for pid in pj if (pid,'DEAT') in rec and (pid,'BURI') in rec and rec[(pid,'DEAT')][1]==rec[(pid,'BURI')][1]]
for s in same: print('   ',s[0],pj[s[0]]['name'],s[1],s[2])
print('  total:',len(same))
