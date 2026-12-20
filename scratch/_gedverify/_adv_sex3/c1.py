import json, collections, hashlib, re
R="record/"
b=open(R+"hunter-knotts.ged","rb").read()
print("md5", hashlib.md5(b).hexdigest(), "bytes", len(b))
L=b.decode("utf-8").split("\n")
if L and L[-1]=="": L=L[:-1]
print("lines", len(L))

# 1. keys in persons.json / events.json
P=json.load(open(R+"persons.json",encoding="utf-8"))
E=json.load(open(R+"events.json",encoding="utf-8"))
def keys(o):
    s=set()
    if isinstance(o,dict):
        for k,v in o.items(): s.add(k); s|=keys(v)
    elif isinstance(o,list):
        for v in o: s|=keys(v)
    return s
pk=keys(P); ek=keys(E)
print("persons.json top-level keys:", sorted({k for d in (P if isinstance(P,list) else P.values()) for k in d}) if isinstance(P,list) else "notlist")
print("persons.json ANY nested key matching sex/gend/male:", sorted(k for k in pk if re.search(r"sex|gend|male",k,re.I)))
print("events.json  ANY nested key matching sex/gend/male:", sorted(k for k in ek if re.search(r"sex|gend|male",k,re.I)))
PJ=json.load(open(R+"persons_joined.json",encoding="utf-8"))
jk=keys(PJ)
print("persons_joined ANY key sex/gend:", sorted(k for k in jk if re.search(r"sex|gend|male",k,re.I)))
print("n persons.json", len(P), "n persons_joined", len(PJ))

# 2. SEX lines and level-2 children
sexidx=[i for i,l in enumerate(L) if l.startswith("1 SEX")]
print("count '1 SEX' lines:", len(sexidx))
print("SEX value tally:", collections.Counter(L[i][6:] for i in sexidx))
withchild=[i for i in sexidx if i+1<len(L) and L[i+1].startswith("2 ")]
print("SEX lines with a level-2 child:", len(withchild))
# any level-2 SOUR anywhere in file, and under what parents
par=None; under=collections.Counter()
for l in L:
    if l.startswith("1 "): par=l.split()[1]
    if l.startswith("2 SOUR"): under[par]+=1
print("2 SOUR grouped by level-1 parent tag:", dict(under))
