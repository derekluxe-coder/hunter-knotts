import os
ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT,"scratch","_gedverify","audited.ged")
L = open(G, encoding="utf-8").read().split("\n")[:-1]
files = [(i+1,l[7:]) for i,l in enumerate(L) if l.startswith("2 FILE ")]
paths = [(n,v) for n,v in files if v.startswith("media/")]
unres = [(n,v) for n,v in paths if not os.path.exists(os.path.join(ROOT,"deploy/main",v))]
print("media/ paths NOT at deploy/main/media/:", len(unres))
index = {}
for dp,dn,fn in os.walk(ROOT):
    if os.sep+".git" in dp: continue
    for f in fn: index.setdefault(f, []).append(os.path.relpath(dp, ROOT))
for n,v in unres:
    b = os.path.basename(v)
    print(f"\nline {n}: {v}\n    found in: {index.get(b, 'NOWHERE')}")
