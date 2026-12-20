import os, re, json, collections
ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT, "scratch", "_gedverify", "audited.ged")
L = open(G, encoding="utf-8").read().split("\n")[:-1]
print("lines:", len(L))

files = [(i+1, l[7:]) for i,l in enumerate(L) if l.startswith("2 FILE ")]
print("FILE count:", len(files))

# classify
nonpath = [(n,v) for n,v in files if not v.startswith("media/")]
paths   = [(n,v) for n,v in files if v.startswith("media/")]
print("non-media/ FILE values:", len(nonpath))
print("media/ FILE values:", len(paths))
schemes = collections.Counter(v.split(":")[0] for n,v in nonpath if ":" in v)
print("schemes:", dict(schemes))
print("non-path without any colon:", [(n,v) for n,v in nonpath if ":" not in v][:10])

# existence of media files, rooted at each candidate base
bases = ["record","out","deploy/main/record","deploy/share/record","deploy/main","deploy/share","."]
for b in bases:
    ok = sum(1 for n,v in files if os.path.exists(os.path.join(ROOT,b,v)))
    print(f"  base {b:22s} resolve {ok}/{len(files)}")

# which media/ paths exist nowhere in repo
have = set()
for dp,dn,fn in os.walk(ROOT):
    if ".git" in dp: continue
    for f in fn: have.add(f)
missing = sorted({v for n,v in paths if os.path.basename(v) not in have})
print("media/ paths whose basename exists NOWHERE in repo:", len(missing))
for m in missing: print("   MISSING", m)

# ---- SPEC CHECKS ----
# 5.5.1 MULTIMEDIA_LINK embedded form requires FORM {1:1} under FILE
n_obje = sum(1 for l in L if l == "1 OBJE")
n_form3 = sum(1 for l in L if l.startswith("3 FORM"))
n_form2 = sum(1 for l in L if l.startswith("2 FORM"))
print("1 OBJE (embedded):", n_obje, "| 3 FORM:", n_form3, "| 2 FORM:", n_form2,
      [l for l in L if l.startswith("2 FORM")])

# size of the FILE value: 5.5.1 MULTIMEDIA_FILE_REFN size cap
ln = [len(v) for n,v in files]
print("FILE value len: min %d max %d ; >30: %d ; >259: %d" % (min(ln),max(ln),
      sum(1 for x in ln if x>30), sum(1 for x in ln if x>259)))
print("longest FILE value:", max(files,key=lambda t:len(t[1])))

# ---- FIDELITY: do the FILE values match sources.json ids? ----
S = json.load(open(os.path.join(ROOT,"record","sources.json"), encoding="utf-8"))
if isinstance(S, dict): S = S.get("sources", S)
ids = [s["id"] for s in S]
print("sources.json count:", len(ids))
print("FILE values == sources.json ids in order:", [v for n,v in files] == ids)
