import sys, re, json, collections
path = sys.argv[1]
lines = open(path, encoding="utf-8").read().split("\n")
# segment into records
recs=[]; cur=None
for i,l in enumerate(lines,1):
    if l.startswith("0 "):
        cur={"start":i,"head":l,"lines":[]}; recs.append(cur)
    if cur is not None: cur["lines"].append((i,l))
fams=[r for r in recs if r["head"].endswith(" FAM")]
print("FAM records:", len(fams))
sour=[(i,l) for r in fams for (i,l) in r["lines"] if re.match(r"^\d+ SOUR", l)]
print("SOUR lines inside FAM records:", len(sour))
marr=[(i,l) for r in fams for (i,l) in r["lines"] if re.match(r"^\d+ MARR", l)]
print("MARR lines inside FAM records:", len(marr))
print("MARR anywhere in file:", sum(1 for l in lines if re.match(r"^\d+ MARR", l)))
# tag tally inside FAM
tt=collections.Counter()
for r in fams:
    for (i,l) in r["lines"][1:]:
        tt[l.split(" ",2)[1] if len(l.split(" "))>1 else l]+=1
print("FAM subordinate tags:", dict(tt))
print("sample FAM record lines", fams[0]["start"], "-", fams[0]["lines"][-1][0])
for (i,l) in fams[0]["lines"]: print(f"  {i}: {l}")
