import re, os, json, collections
p="scratch/_gedverify/_audited_59bd9eb.ged"
L=open(p,encoding="utf-8").read().splitlines()
files=[l[7:] for l in L if l.startswith("2 FILE ")]
print("total 2 FILE:",len(files))
noext=[f for f in files if not re.search(r"\.[A-Za-z0-9]{1,5}$", os.path.basename(f))]
print("no filename extension:",len(noext))
ext=collections.Counter(os.path.splitext(f)[1].lower() for f in files)
print("extension tally:",dict(ext))
print("\n--- all extensionless values ---")
for f in sorted(set(noext)): print("  ",f)
print("\ndistinct extensionless:",len(set(noext)))
