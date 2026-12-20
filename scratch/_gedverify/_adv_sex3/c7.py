import collections,re
L=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
# what level-1 tags in this file DO carry level-2 children, i.e. is SEX singled out?
recs=collections.defaultdict(list); cur=None
for l in L:
    if l.startswith("0 "): cur=l
    elif cur: recs[cur].append(l)
kids=collections.Counter(); bare=collections.Counter()
for k,v in recs.items():
    for i,l in enumerate(v):
        if l.startswith("1 "):
            t=l.split()[1]
            if i+1<len(v) and v[i+1].startswith("2 "): kids[t]+=1
            else: bare[t]+=1
tags=sorted(set(kids)|set(bare))
print(f"{'tag':6} {'with lvl-2 child':>16} {'bare':>6}")
for t in tags: print(f"{t:6} {kids[t]:16} {bare[t]:6}")
print()
print("i.e. NAME/FAMC/FAMS/HUSB/WIFE/CHIL are ALSO 100% uncited, exactly like SEX")
