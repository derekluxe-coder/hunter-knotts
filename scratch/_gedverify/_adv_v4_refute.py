import os, re, hashlib, collections
root = r'C:\users\derek\hunter-knotts'
p = os.path.join(root,'record','hunter-knotts.ged')
raw = open(p,'rb').read()
print('md5', hashlib.md5(raw).hexdigest(), 'bytes', len(raw))
L = raw.decode('utf-8').split('\n')
if L and L[-1]=='' : L=L[:-1]
print('lines', len(L))
files = [(i+1, l[7:]) for i,l in enumerate(L) if l.startswith('2 FILE ')]
print('FILE count', len(files))
# classify
nonpath = [(n,v) for n,v in files if not v.startswith('media/')]
print('non-media/ prefixed FILE values:', len(nonpath))
for n,v in nonpath[:40]: print('   ', n, repr(v))
