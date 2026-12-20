import json, re, sys, collections
GED='record/hunter-knotts.ged'
lines=[l.rstrip('\n') for l in open(GED,encoding='utf-8-sig')]

# parse
recs=[]; cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^(\d+) (?:@([^@]+)@ )?(\w+)(?: (.*))?$', l)
    if not m: print('UNPARSED',i,repr(l)); continue
    lvl,xref,tag,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    if lvl==0:
        cur={'xref':xref,'tag':tag,'line':i,'sub':[]}; recs.append(cur)
    else:
        cur['sub'].append((lvl,tag,val,i))

indi={r['xref']:r for r in recs if r['tag']=='INDI'}
fam={r['xref']:r for r in recs if r['tag']=='FAM'}
print('INDI',len(indi),'FAM',len(fam))

# tag census for MARR-ish
tags=collections.Counter(t for r in recs for (lvl,t,v,i) in r['sub'] if lvl==1)
print('MARR in file:',tags.get('MARR',0),'| level-1 tags:',dict(sorted(tags.items())))

def sub1(r,tag): return [v for (lvl,t,v,i) in r['sub'] if lvl==1 and t==tag]

# spouse links from FAM
spouse_of=collections.defaultdict(set)
for fx,f in fam.items():
    h=[v.strip('@') for v in sub1(f,'HUSB')]; w=[v.strip('@') for v in sub1(f,'WIFE')]
    for a in h:
        for b in w: spouse_of[a].add(b); spouse_of[b].add(a)

J={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
E=json.load(open('record/events.json',encoding='utf-8'))
ebyid={e.get('event_id'):e for e in E}

print('\n=== the five cited persons, as emitted ===')
for pid in ['P0128','P0129','P0105','P0130','P0132']:
    r=indi.get(pid)
    body=[(lvl,t,v) for (lvl,t,v,i) in r['sub']]
    print(pid, 'ged line',r['line'], 'subtags=',body,
          '| FAMS=',sub1(r,'FAMS'),'FAMC=',sub1(r,'FAMC'),'spouses_in_graph=',sorted(spouse_of.get(pid,[])))
    p=J[pid]
    print('     json: role=%r marriage=%s' % (p.get('role'), json.dumps(p.get('marriage'),ensure_ascii=False)))

print('\n=== EVERY joined person with a structured marriage{} : is it in the FAM graph? ===')
name2id=collections.defaultdict(list)
for pid,p in J.items(): name2id[p['name']].append(pid)
missing=[]
for pid,p in J.items():
    m=p.get('marriage')
    if not m: continue
    sp=None
    ev=ebyid.get(m.get('event_id')) or {}
    sp=ev.get('spouse_name')
    ingraph=sorted(spouse_of.get(pid,[]))
    if not ingraph:
        missing.append((pid,p['name'],sp,m.get('date'),m.get('place'),m.get('confidence')))
print('persons with marriage{} total:', sum(1 for p in J.values() if p.get('marriage')))
print('of those, ZERO spouse link in the .ged FAM graph:', len(missing))
for row in missing: print('   ',row)

print('\n=== named-spouse persons whose stated partner exists as a person but no FAM ===')
for pid,p in J.items():
    role=(p.get('role') or '')
    mm=re.match(r'^(wife|husband) of (.+)$', role)
    if mm:
        partner=mm.group(2)
        cand=name2id.get(partner,[])
        print(' ',pid,repr(p['name']),'role=',repr(role),'partner_ids=',cand,
              'spouses_in_graph=',sorted(spouse_of.get(pid,[])))

print('\n=== does ANY marriage date/place appear anywhere in the .ged? ===')
hits=[ (i,l) for i,l in enumerate(lines,1) if '1800' in l or '1749' in l ]
print('lines containing 1800 or 1749:', len(hits))
for i,l in hits[:12]: print('   ',i,l[:150])
