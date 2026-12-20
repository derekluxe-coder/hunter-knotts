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

for c in conf:
    if c['status'].strip().upper()!='OPEN': continue
    a=c.get('ahn')
    pid=by_ahn.get(int(a)) if a is not None else None
    if not pid or pid not in blocks: continue
    b=blocks[pid]
    print('='*100)
    print('%s  ahn %s  %s  -> %s %r'%(c['conflict_id'],a,c['status'],pid,pj[pid]['name']))
    print('TEXT:',c['text'][:700].replace('\n',' '))
    print('RESOLVES_IF:',str(c.get('resolves_if'))[:250].replace('\n',' '))
    print('GED:')
    for i,l in b: print('   %5d| %s'%(i,l))
