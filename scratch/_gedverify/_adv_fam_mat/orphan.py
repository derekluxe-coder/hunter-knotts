import re
ged=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().split("\n")
defined=set(re.match(r"^0 (@S\d+@) SOUR$",l).group(1) for l in ged if re.match(r"^0 @S\d+@ SOUR$",l))
cited=set(m.group(1) for l in ged if (m:=re.match(r"^\d+ SOUR (@S\d+@)$",l)))
print("SOUR records defined:", len(defined))
print("SOUR records cited from anywhere:", len(cited))
print("ORPHAN SOUR records (defined, cited by nothing):", len(defined-cited))
print("\ncitation lines by level:")
import collections
print(collections.Counter(l.split(" ")[0] for l in ged if re.match(r"^\d+ SOUR @S",l)))
print("\nrecord types that carry a SOUR citation:")
cur=None; own=collections.Counter()
for l in ged:
    if l.startswith("0 "): cur=l.split(" ")[-1]
    if re.match(r"^\d+ SOUR @S",l): own[cur]+=1
print(dict(own))
# which tag is the parent of each citation
par=collections.Counter(); last1=None
for l in ged:
    if l.startswith("1 "): last1=l.split(" ")[1]
    if re.match(r"^2 SOUR @S",l): par[last1]+=1
print("parent tag of each level-2 SOUR citation:", dict(par))
