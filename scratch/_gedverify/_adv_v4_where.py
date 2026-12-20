import os
root = r'C:\users\derek\hunter-knotts'
SEP = os.sep
L = open(os.path.join(root,'record','hunter-knotts.ged'),encoding='utf-8').read().split('\n')
files=[(i+1,l[7:]) for i,l in enumerate(L) if l.startswith('2 FILE ')]
media=[(n,v) for n,v in files if v.startswith('media/')]
unres=[(n,v) for n,v in media if not os.path.exists(os.path.join(root,'deploy','main',v))]
print('media/ values NOT under deploy/main:', len(unres))
loc={}
for dp,dn,fn in os.walk(root):
    if '.git' in dp.split(SEP): continue
    rel = os.path.relpath(dp,root).replace(SEP,'/')
    for f in fn: loc.setdefault(f,[]).append(rel)
for n,v in unres:
    b=os.path.basename(v)
    print('  line %d: %s' % (n,v))
    print('      found in: %s' % (loc.get(b,'NOWHERE'),))
