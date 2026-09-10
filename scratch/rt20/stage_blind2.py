# stage_blind2.py - neutral folders for the RT0020 round-2 runs (out/_tmp/blind2/sNN).
import json, os, shutil

ROOT = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(ROOT, "scratch", "vision_test", "engine")
DEST = os.path.join(ROOT, "out", "_tmp", "blind2")

runs = [r.strip() for r in open(os.path.join(ROOT, "scratch", "rt20", "runs_r2.txt"),
                                encoding="utf-8") if r.strip()]
if os.path.isdir(DEST):
    shutil.rmtree(DEST, ignore_errors=True)
os.makedirs(DEST, exist_ok=True)

manifest = []
for i, run in enumerate(runs, 1):
    slot = "s%02d" % i
    src, dst = os.path.join(ENG, run), os.path.join(DEST, slot)
    os.makedirs(dst, exist_ok=True)
    for f in ("prompt.txt", "c1.jpg", "c2.jpg", "c3.jpg", "t1.jpg"):
        p = os.path.join(src, f)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(dst, f))
    manifest.append({"slot": slot, "run": run,
                     "reader": "cowork-opus" if "cowork-opus" in run else "cowork-fable"})
    print("%s  %s" % (slot, run))

json.dump(manifest, open(os.path.join(ROOT, "scratch", "rt20", "blind2_manifest.json"),
                         "w", encoding="utf-8"), indent=1)
print("\n%d staged" % len(manifest))
