import os, sys
SEP = chr(92)
tree = set()
for root in ('record', 'dna'):
    for dp, dn, fn in os.walk(root):
        for f in fn:
            tree.add(os.path.join(dp, f).replace(SEP, '/'))
man = set()
for line in open('scratch/dna/_pre.md5', encoding='utf-8'):
    line = line.rstrip('\n')
    if not line:
        continue
    man.add(line.split(' *', 1)[1])
print("tree files:", len(tree), " manifest files:", len(man))
print("IN TREE, NOT IN MANIFEST:", sorted(tree - man))
print("IN MANIFEST, NOT ON DISK:", sorted(man - tree))
