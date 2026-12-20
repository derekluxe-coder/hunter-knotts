import json, re, collections
GED='record/hunter-knotts.ged'
lines=open(GED,encoding='utf-8-sig').read().split('\n')
indi={}; cur=None
for ln in lines:
    m=re.match(r'^0 @([^@]+)@ INDI$',ln)
    if m: cur=m.group(1); indi[cur]=collections.defaultdict(list); continue
    if ln.startswith('0 '): cur=None; continue
    if cur:
        m2=re.match(r'^1 ([A-Z0-9_]+)(?: (.*))?$',ln)
        if m2: indi[cur][m2.group(1)].append(m2.group(2))

E=json.load(open('record/events.json',encoding='utf-8'))
M=[e for e in E if e.get('type')=='marriage']
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
P=json.load(open('record/persons.json',encoding='utf-8'))
# replicate build.py resolution
def resolve(e):
    if e.get('person_ahn') is not None:
        return idmap['by_ahn'].get(str(e['person_ahn'])), 'by_ahn'
    if e.get('subject_is_not_a_person'):
        return None, 'subject_is_not_a_person -> NO person_id at all'
    label=e.get('person_name') or ''
    clean=re.sub(r'\s*\(.*?\)\s*$','',label).strip()
    hit=[p for p in P if p['name']==clean]
    if hit:
        return idmap['by_ahn'].get(str(hit[0]['ahn'][0])) if hit[0].get('ahn') else idmap['by_label'].get(label), 'clean-name match'
    return idmap['by_label'].get(label), 'minted by label'

cat=collections.Counter(); rows=[]
for e in M:
    pid,how=resolve(e)
    if pid is None or pid not in indi:
        cat['event never reaches ANY individual']+=1; st='GONE(no subject)'
    elif indi[pid].get('FAMS'):
        cat['couple survives as FAM, date+place lost']+=1; st='FAM(date lost)'
    else:
        cat['subject present but has NO FAMS -> marriage invisible']+=1; st='GONE(no FAM)'
    rows.append((e['event_id'],pid,st,e.get('date'),(e.get('person_name') or '')[:46],(e.get('place') or '')[:40]))
for k,v in cat.items(): print(f'  {k}: {v}')
print()
print('--- every marriage whose trace is COMPLETELY absent from the .ged ---')
for r in sorted(rows):
    if r[2].startswith('GONE'): print('  ',r[0],r[1],r[2],r[3],'|',r[4],'|',r[5])
print()
print('MARR/DIV/ENGA/MARB/ANUL level-tag count in file:',
      sum(1 for ln in lines if re.match(r'^[0-9] (MARR|DIV|ENGA|MARB|ANUL)\b',ln)))
