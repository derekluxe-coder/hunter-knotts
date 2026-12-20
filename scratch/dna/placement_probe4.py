# -*- coding: utf-8 -*-
import json, os, collections
ROOT = r"C:\users\derek\hunter-knotts"; G=os.path.join(ROOT,"dna","gedmatch")
new = json.load(open(os.path.join(G,"NEW_vs_FTDNA_20260919.json"),encoding="utf-8"))
full= json.load(open(os.path.join(G,"onetomany_20260919.json"),encoding="utf-8"))["data"]
seg = json.load(open(os.path.join(G,"segments_20260919.json"),encoding="utf-8"))["segments"]
nk = {r["kit_num"] for r in new}
xkits = {r["kit_num"] for r in full if (r.get("x_shared_cm") or 0)>0}
byk = collections.defaultdict(list)
for s in seg:
    byk[s[0]].append((s[2], int(s[3]), int(s[4]), float(s[5])))
xsegs = [s for k in xkits for s in byk.get(k,[])]
print("X-certified kits' own segments:", len(xsegs), sorted(collections.Counter(c for c,_,_,_ in xsegs).items()))
print("file order sorted desc by cM?", all(new[i]["shared_cm"]>=new[i+1]["shared_cm"] for i in range(len(new)-1)))
for thresh in (1,5_000_000,10_000_000):
    tight=set()
    for k in nk:
        if k in xkits: continue
        for c,a,b,cm in byk.get(k,[]):
            for c2,a2,b2,cm2 in xsegs:
                if c==c2 and c!="X" and min(b,b2)-max(a,a2) >= thresh:
                    tight.add(k); break
            if k in tight: break
    print("tight overlap >= %d bp with an X-certified kit's own segment:"%thresh, len(tight))
# segment coverage stats for new pool
have = sum(1 for r in new if r["kit_num"] in byk)
print("new-pool rows with >=1 segment record:", have, "of", len(new))
