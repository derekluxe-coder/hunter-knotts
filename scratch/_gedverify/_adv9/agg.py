import os,re
L=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().splitlines()
files=[l[7:] for l in L if l.startswith("2 FILE ")]
noext=[f for f in files if not re.search(r"\.[A-Za-z0-9]{1,5}$", os.path.basename(f))]
ext=[f for f in files if f not in noext]
# do the WITH-extension ones resolve relative to the deploy copy of the .ged?
base="deploy/main/record/"   # location of a byte-identical .ged copy
r=sum(1 for f in ext if os.path.exists(base+f))
print(f"with-extension FILE values ({len(ext)}) resolving next to deploy/main/record/*.ged :", r)
base2="deploy/main/"
r2=sum(1 for f in ext if os.path.exists(base2+f))
print(f"same, resolved one level up at deploy/main/                                        :", r2)
# the 27: do they exist as files ANYWHERE under the repo?
found=0
for f in noext:
    for b in ("","deploy/main/","deploy/share/","record/","out/","snap/main/"):
        if os.path.exists(b+f): found+=1; break
print(f"\nextensionless FILE values ({len(noext)}) that exist as a real file anywhere       :", found)
print("-> adding `3 FORM <fmt>` to these would make", found, "of them displayable.")
