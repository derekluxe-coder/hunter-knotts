import json,re
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
conf=json.load(open('record/conflicts.json',encoding='utf-8'))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
by_ahn={int(k):v for k,v in idmap['by_ahn'].items()}
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}
blocks={};cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);blocks[cur]=[];continue
    if l.startswith('0 '): cur=None;continue
    if cur is not None: blocks[cur].append((i,l))

n=0
for c in conf:
    st=c['status'].strip().upper()
    if not st.startswith('OPEN') and 'NARROW' not in st: continue
    a=c.get('subject_ahn') if c.get('subject_ahn') is not None else c.get('ahn')
    if a is None: continue
    try: a=int(a)
    except: continue
    pid=by_ahn.get(a)
    if not pid or pid not in blocks: continue
    b=blocks[pid]
    if not any(re.match(r'^2 (DATE|PLAC) ',l) for i,l in b): continue
    n+=1
    print('='*100)
    print('%s  subject_ahn=%s  status=%s  -> %s %r'%(c['conflict_id'],a,c['status'],pid,pj[pid]['name']))
    print('QUESTION:',str(c.get('question'))[:400].replace('\n',' '))
    for k,v in enumerate(c.get('positions') or []):
        print('   POSITION %d: %s'%(k+1,str(v)[:300].replace('\n',' ')))
    print('RESOLVES_IF:',str(c.get('resolves_if'))[:200].replace('\n',' '))
    print('GED ASSERTS:')
    for i,l in b: print('   %5d| %s'%(i,l))
print('\nTOTAL open/narrowed conflicts on a person the ged gives a dated/placed fact:',n)
