import os,io
ROOT=r"C:\users\derek\hunter-knotts"
vals=[l.rstrip("\n")[7:] for l in io.open(os.path.join(ROOT,"record","hunter-knotts.ged"),encoding="utf-8") if l.startswith("2 FILE ")]
for b in ["snap/main","snap"]:
    hit=sum(1 for v in vals if os.path.isfile(os.path.join(ROOT,b,v.replace("/",os.sep))))
    print(f"{hit:4d}/{len(vals)}  resolving against {b}/")
dead6=[v for v in vals if v.startswith("media/") and not os.path.isfile(os.path.join(ROOT,"deploy","main",v.replace("/",os.sep)))]
for d in dead6:
    print("  ",d,"| in snap/main:",os.path.isfile(os.path.join(ROOT,"snap","main",d.replace("/",os.sep))))
