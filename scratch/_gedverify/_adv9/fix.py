import re,os
src="scratch/_gedverify/_audited_59bd9eb.ged"
L=open(src,encoding="utf-8").read().splitlines()
out=[]
for l in L:
    out.append(l)
    if l.startswith("2 FILE "):
        v=l[7:]
        ext=os.path.splitext(v)[1].lstrip(".").lower() or "jpeg"
        out.append("3 FORM "+ext)
open("scratch/_gedverify/_adv9/withform.ged","w",encoding="utf-8",newline="\n").write("\n".join(out)+"\n")
print("wrote withform.ged  lines:",len(out),"  added 3 FORM:",sum(1 for x in out if x.startswith("3 FORM ")))
