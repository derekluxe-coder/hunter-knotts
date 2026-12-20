# Independent check: which precision values exist, what the record SAYS about
# each ABT-emitted fact, and whether both forms are spec-legal.
import json,re
ged=open('record/hunter-knotts.ged',encoding='utf-8').read().splitlines()
cur=None
for i,l in enumerate(ged,1):
    m=re.match(r'^0 @(P\d+)@ INDI',l)
    if m: cur=m.group(1)
    if l.startswith('2 DATE ABT'):
        print(f'ged line {i}: {cur}  {l!r}   (tag above: {ged[i-2]!r})')
pj={p["id"]:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
for pid,t in [('P0039','death'),('P0045','birth'),('P0056','birth'),('P0057','birth'),('P0190','birth')]:
    p=pj[pid]
    print('\n',pid,p['name'],'life_string=',repr(p.get('life_string')))
    for e in p.get('events',[]):
        if e['type']==t and e.get('date_precision')=='year':
            print('   conf=',e.get('confidence'),'| basis=',(e.get('basis') or '')[:160])
