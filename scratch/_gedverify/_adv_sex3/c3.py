import json,re,collections
R="record/"
P=json.load(open(R+"persons_joined.json",encoding="utf-8"))
L=open(R+"hunter-knotts.ged",encoding="utf-8").read().split("\n")
byid={p["id"]:p for p in P}
recs=collections.defaultdict(list); cur=None
for l in L:
    if l.startswith("0 @"): cur=l.split("@")[1]
    elif cur: recs[cur].append(l)
role=collections.defaultdict(set)
for k,v in recs.items():
    if k.startswith("F"):
        for l in v:
            m=re.match(r"1 (HUSB|WIFE) @([^@]+)@",l)
            if m: role[m.group(2)].add(m.group(1))
gsex={k:[l[6:] for l in v if l.startswith("1 SEX ")][0] for k,v in recs.items() if any(l.startswith("1 SEX ") for l in v)}
# which non-parity people, and are they visible another way?
import subprocess
tiers=json.load(open("scratch/_gedverify/_adv_sex3/tiers.json")) if False else None
