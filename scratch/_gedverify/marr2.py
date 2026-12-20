import json,re,collections
E=json.load(open('record/events.json',encoding='utf-8'))
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
by_ahn={a:p['id'] for p in P for a in (p['ahn'] or [])}
def clean(s): return re.sub(r"\s*\(.*?\)\s*$","",s or "").strip()
n2=collections.defaultdict(list)
for p in P: n2[clean(p['name']).lower()].append(p['id'])
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'x':m.group(1),'t':m.group(2),'ln':i+1,'L':[]}; recs.append(cur)
    elif cur is not None: cur['L'].append((i+1,l))
fams=collections.defaultdict(list)
for r in recs:
    if r['t']=='INDI':
        for ln,l in r['L']:
            if l.startswith('1 FAMS'): fams[r['x']].append(re.match(r'1 FAMS @([^@]+)@',l).group(1))
mar=[e for e in E if e.get('type')=='marriage']
res=collections.Counter(); unres=[]
withdate=0
for e in mar:
    if e.get('date'): withdate+=1
    pid = by_ahn.get(e['person_ahn']) if e.get('person_ahn') is not None else (n2.get(clean(e.get('person_name') or '').lower()) or [None])[0]
    if pid is None: res['subject unresolved']+=1; unres.append((e['event_id'],e.get('person_name'))); continue
    if fams.get(pid): res['spouse-pair survives as a FAM (date/place lost)']+=1
    else: res['NO FAM at all for this person — marriage entirely absent']+=1; unres.append((e['event_id'],pid,byid[pid]['name'],e.get('date'),e.get('place')))
print('marriage events:',len(mar),'with a date:',withdate)
for k,v in res.items(): print(' ',k,v)
print('\nmarriages with no FAM / unresolved:')
for u in unres: print('  ',u)
# total dates+places lost
print('\ndistinct marriage DATE values that appear nowhere in the .ged:')
g=open('record/hunter-knotts.ged',encoding='utf-8').read()
lost=0
for e in mar:
    d=e.get('date')
    if d and re.match(r'\d{4}',d):
        y=d[:4]
        lost+=1
print('  marriage events carrying a date:',withdate,'; MARR tags:',len(re.findall(r'^\d MARR',g,re.M)),
      '; DIV/ENGA/MARB/ANUL tags:',len(re.findall(r'^\d (?:DIV|ENGA|MARB|ANUL)',g,re.M)))
# marriage-adjacent types
adj=[e for e in E if e.get('type') in ('marriage_bond','marriage_index','marital_history','marital_status')]
print('  marriage-adjacent events (bond/index/history/status):',len(adj))
