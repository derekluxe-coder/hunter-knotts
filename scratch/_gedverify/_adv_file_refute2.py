import os, io, re, json, collections
ROOT = r"C:\users\derek\hunter-knotts"
ged = os.path.join(ROOT, "record", "hunter-knotts.ged")
L = io.open(ged, encoding="utf-8").read().split("\n")
# map @Sn@ -> FILE value
cur=None; sfile={}; stitl={}
for ln in L:
    m=re.match(r"^0 (@S\d+@) SOUR$", ln)
    if m: cur=m.group(1); continue
    if ln.startswith("0 "): cur=None; continue
    if cur and ln.startswith("2 FILE "): sfile[cur]=ln[7:]
    if cur and ln.startswith("1 TITL "): stitl[cur]=ln[7:]
cites=[ln[7:] for ln in L if ln.startswith("2 SOUR @")]
print("2 SOUR citation lines:", len(cites), " distinct sources cited:", len(set(cites)))
bases=["deploy/main","deploy/share","record","out","deploy/main/record","deploy/share/record",""]
def resolves(v):
    return any(os.path.isfile(os.path.join(ROOT,b,v.replace("/",os.sep))) for b in bases)
dead=set()
for x,v in sfile.items():
    if not resolves(v): dead.add(x)
badcites=[c for c in cites if c in dead]
print("cited sources with a dead FILE under ANY base:", len(set(badcites)))
for s in sorted(set(badcites), key=lambda z:int(z[2:-1])):
    print("  ", s, "->", sfile[s], "| cited", cites.count(s), "x")
print("total citation lines landing on dead target:", len(badcites))
# resolution as-published (from dir of the .ged)
pub=[c for c in cites if not os.path.isfile(os.path.join(ROOT,"record",sfile[c].replace("/",os.sep)))]
print("citation lines whose media is unresolvable from record/:", len(pub), "of", len(cites))
# does a media dir exist next to any published copy?
for d in ["record","out","deploy/main/record","deploy/share/record","","deploy/main","deploy/share"]:
    p=os.path.join(ROOT,d,"media")
    print(f"  media dir exists in {d or '<root>'}: {os.path.isdir(p)}", (len(os.listdir(p)) if os.path.isdir(p) else ""))
