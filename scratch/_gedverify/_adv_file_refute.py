import os, io, collections
ROOT = r"C:\users\derek\hunter-knotts"
ged = os.path.join(ROOT, "record", "hunter-knotts.ged")
vals = []
for ln in io.open(ged, encoding="utf-8"):
    ln = ln.rstrip("\n")
    if ln.startswith("2 FILE "):
        vals.append(ln[len("2 FILE "):])
print("total FILE lines:", len(vals), " distinct:", len(set(vals)))
bases = {
 "record/ (dir of the .ged itself)": "record",
 "out/": "out",
 "deploy/main/record/": os.path.join("deploy","main","record"),
 "deploy/share/record/": os.path.join("deploy","share","record"),
 "deploy/main/ (one level UP)": os.path.join("deploy","main"),
 "deploy/share/ (one level UP)": os.path.join("deploy","share"),
 "repo root": "",
}
for label, b in bases.items():
    hit = sum(1 for v in vals if os.path.isfile(os.path.join(ROOT, b, v.replace("/", os.sep))))
    print(f"{hit:4d}/{len(vals)}  {label}")
nonpath = [v for v in vals if ":" in v.split("/")[0]]
print("FILE values that are opaque colon ids:", len(set(nonpath)), "occurrences", len(nonpath))
media = [v for v in vals if v.startswith("media/")]
missing_anywhere = sorted({v for v in media if not any(
    os.path.isfile(os.path.join(ROOT, b, v.replace("/", os.sep))) for b in bases.values())})
print("media/ paths absent under EVERY base:", len(missing_anywhere))
for m in missing_anywhere: print("   ", m)
