import os
root = r'C:\users\derek\hunter-knotts'
L = open(os.path.join(root,'record','hunter-knotts.ged'),encoding='utf-8').read().split('\n')
files=[l[7:] for l in L if l.startswith('2 FILE ')]
print('total FILE', len(files), 'unique', len(set(files)))
bases = ['record','out','deploy/main/record','deploy/share/record','deploy/main','deploy/share','.','media']
for b in bases:
    ok = sum(1 for v in files if os.path.exists(os.path.join(root,b,v)))
    print(f'  base={b:22s} resolve {ok}/{len(files)}')
# which media/ paths are missing anywhere in repo
media = [v for v in files if v.startswith('media/')]
print('media/-prefixed', len(media))
# build index of all basenames anywhere in repo
idx=set()
for dp,dn,fn in os.walk(root):
    if '.git' in dp.split(os.sep): continue
    for f in fn: idx.add(f)
missing = sorted({v for v in media if os.path.basename(v) not in idx})
print('media/ values whose BASENAME exists nowhere in repo:', len(missing))
for m in missing: print('   MISSING', m)
