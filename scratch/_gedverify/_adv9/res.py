import os,re
L=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().splitlines()
files=[l[7:] for l in L if l.startswith("2 FILE ")]
hit=miss=0; ex=[]
for f in files:
    for base in ("", "record/", "out/", "deploy/main/record/", "deploy/share/record/"):
        if os.path.exists(base+f): hit+=1; break
    else:
        miss+=1
        if len(ex)<5: ex.append(f)
print("FILE values that resolve to a real file on disk:",hit)
print("FILE values that do NOT resolve                :",miss)
print("examples of non-resolving:",ex)
print("\nmedia/ dir exists at repo root?", os.path.isdir("media"))
for base in ("record/media","out/media","deploy/main/record/media"):
    print(f"  {base} exists?", os.path.isdir(base), (len(os.listdir(base)) if os.path.isdir(base) else ""))
