import json, re, collections
R=r"C:/users/derek/hunter-knotts/"
E=json.load(open(R+"record/events.json",encoding="utf-8"))
PJ=json.load(open(R+"record/persons_joined.json",encoding="utf-8"))
G=open(R+"record/hunter-knotts.ged",encoding="utf-8").read().splitlines()

fams=collections.OrderedDict(); cur=None
for ln in G:
    m=re.match(r"^0 @(F\d+)@ FAM$",ln)
    if m: cur=m.group(1); fams[cur]={"HUSB":None,"WIFE":None,"CHIL":[]}; continue
    if ln.startswith("0 "): cur=None; continue
    if cur:
        m=re.match(r"^1 (HUSB|WIFE|CHIL) @([^@]+)@$",ln)
        if m:
            if m.group(1)=="CHIL": fams[cur]["CHIL"].append(m.group(2))
            else: fams[cur][m.group(1)]=m.group(2)
gedindi=set(re.match(r"^0 @([^@]+)@ INDI$",l).group(1) for l in G if re.match(r"^0 @([^@]+)@ INDI$",l))
pairset=set(); inanyfam=set()
for f,r in fams.items():
    if r["HUSB"] and r["WIFE"]: pairset.add(frozenset((r["HUSB"],r["WIFE"])))
    for k in ("HUSB","WIFE"):
        if r[k]: inanyfam.add(r[k])
print("ged: INDI",len(gedindi),"FAM",len(fams),"couples(H+W)",len(pairset))

by_ahn={}; by_name={}
for p in PJ:
    for a in (p.get("ahn") or []): by_ahn.setdefault(a,p["id"])
    by_name.setdefault(p["name"],p["id"])
def resolve(ahn,name):
    if ahn is not None and ahn in by_ahn: return by_ahn[ahn]
    return by_name.get(name)

M=[e for e in E if e.get("type")=="marriage"]
cnt=collections.Counter(); rows=[]
for e in M:
    pid=resolve(e.get("person_ahn"), e.get("person_name"))
    sid=resolve(e.get("spouse_ahn"), e.get("spouse_name"))
    if pid is None: st="D subject not a person in the database at all"
    elif pid and sid and frozenset((pid,sid)) in pairset: st="A couple IS a FAM (date+place lost)"
    elif pid in inanyfam: st="C person is in a FAM but not with this spouse"
    else: st="B NO FAM at all - marriage entirely absent"
    cnt[st]+=1; rows.append((e["event_id"],st,e.get("date"),e.get("person_name"),e.get("spouse_name"),e.get("place")))
print("\nmarriage events:",len(M),"| all dated:",all(e.get("date") for e in M))
for k,v in sorted(cnt.items()): print(f"  {v:3d}  {k}")
print("\n--- B/C/D: no couple-level trace in the ged ---")
for r in sorted(rows,key=lambda x:x[1]):
    if not r[1].startswith("A"): print("  ",r[0],r[1][0],r[2],"|",r[3],"x",r[4],"|",r[5])
print("\npersons_joined with non-null marriage fact:",sum(1 for p in PJ if p.get("marriage")))
print("MARR tags in ged:",sum(1 for l in G if re.match(r"^\d+ MARR",l)))
print("any couple-event tag (MARR/DIV/ENGA/MARB/MARL/ANUL/MARC/MARS):",
      sum(1 for l in G if re.match(r"^\d+ (MARR|DIV|ENGA|MARB|MARL|ANUL|MARC|MARS)\b",l)))
print("NOTE tags in ged:",sum(1 for l in G if re.match(r"^\d+ NOTE\b",l)))
txt="\n".join(G)
print("marriage ISO dates present verbatim anywhere in ged:",sum(1 for e in M if e.get("date") and e["date"] in txt))
# how many marriage PLACES survive anywhere
print("marriage places present verbatim anywhere in ged:",sum(1 for e in M if e.get("place") and e["place"] in txt))
