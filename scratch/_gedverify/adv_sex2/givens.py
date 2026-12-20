import json,os
REC=r"C:\users\derek\hunter-knotts\record"
persons=json.load(open(os.path.join(REC,"persons_joined.json"),encoding="utf-8"))
gs=[(p["id"],p["name"],p["name"].split(",")[0].split()[-1]) for p in persons]
# does _given ever equal the FIRST token (a plausible given name)?
first_eq=[g for g in gs if g[2]==g[1].split()[0]]
print("cases where _given == first token of name:", len(first_eq), first_eq[:5])
import collections
print("distinct _given values:", len(set(g[2] for g in gs)))
print(sorted(set(g[2] for g in gs)))
