# stage_blind.py - copy each PENDING RT0020 run into a NEUTRAL folder.
# The engine's own folder name carries the target id and the reader family
# ("nh1855-i237-distribution__cowork-opus__..."), which would tell a blind reader
# what it is about to look at.  out/_tmp/blind/rNN/ carries nothing but the prompt
# and the four crops.
import json, os, shutil

ROOT = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(ROOT, "scratch", "vision_test", "engine")
DEST = os.path.join(ROOT, "out", "_tmp", "blind")

runs = [r.strip() for r in open(os.path.join(ROOT, "scratch", "rt20", "runs.txt"),
                                encoding="utf-8") if r.strip()]
seen, ordered = set(), []
for r in runs:
    if r not in seen:
        seen.add(r); ordered.append(r)

if os.path.isdir(DEST):
    shutil.rmtree(DEST, ignore_errors=True)
os.makedirs(DEST, exist_ok=True)

manifest = []
for i, run in enumerate(ordered, 1):
    slot = "r%02d" % i
    src = os.path.join(ENG, run)
    dst = os.path.join(DEST, slot)
    os.makedirs(dst, exist_ok=True)
    for f in ("prompt.txt", "c1.jpg", "c2.jpg", "c3.jpg", "t1.jpg"):
        p = os.path.join(src, f)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(dst, f))
    reader = "cowork-opus" if "cowork-opus" in run else "cowork-fable"
    manifest.append({"slot": slot, "run": run, "reader": reader,
                     "folder": dst.replace("\\", "/")})
    print("%s  %-22s  %s" % (slot, reader, run))

json.dump(manifest, open(os.path.join(ROOT, "scratch", "rt20", "blind_manifest.json"),
                         "w", encoding="utf-8"), indent=1)
print("\n%d runs staged under %s" % (len(manifest), DEST))
