import json,re,collections
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
conf=json.load(open('record/conflicts.json',encoding='utf-8'))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
by_ahn={int(k):v for k,v in idmap['by_ahn'].items()}
pj={p['id']:p for p in json.load(open('record/persons_joined.json',encoding='utf-8'))}

print('conflict statuses:')
for s,n in collections.Counter(c['status'] for c in conf).most_common(): print('   %-40s %d'%(s,n))

# parse ged INDI blocks
blocks={};cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);blocks[cur]=[];continue
    if l.startswith('0 '): cur=None;continue
    if cur is not None: blocks[cur].append((i,l))

OPEN=[c for c in conf if 'RESOLVED' not in c['status'].upper() and 'CLOSED' not in c['status'].upper()]
print('\nopen-ish conflicts:',len(OPEN))

# which open conflicts attach to an ahn that IS emitted in the ged
hits=[]
for c in OPEN:
    a=c.get('ahn')
    if a is None: continue
    pid=by_ahn.get(int(a))
    if pid and pid in blocks:
        hits.append((c,pid))
print('open conflicts whose person IS an emitted INDI:',len(hits))

# of those, which persons carry an emitted DATE/PLAC fact (i.e. the ged asserts something)
asserting=[]
for c,pid in hits:
    facts=[(i,l) for i,l in blocks[pid] if re.match(r'^2 (DATE|PLAC) ',l)]
    fams=[(i,l) for i,l in blocks[pid] if re.match(r'^1 FAM[CS] ',l)]
    if facts or fams: asserting.append((c,pid,facts,fams))
print('...of which the ged asserts a dated/placed fact or a family link:',len(asserting))
print()
for c,pid,facts,fams in asserting:
    print('='*100)
    print('conflict %s  ahn %s  %s'%(c['conflict_id'],c['ahn'],c['status']))
    print('  person %s  %r'%(pid,pj[pid]['name']))
    print('  TEXT: %s'%c['text'][:420].replace('\n',' '))
    print('  resolves_if: %s'%str(c.get('resolves_if'))[:200])
    print('  GED ASSERTS:')
    for i,l in blocks[pid]: print('     %5d| %s'%(i,l))
