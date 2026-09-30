import copy, os, sys
sys.path.insert(0, "tools")
from reading_engine import fetch_crop
sys.path.insert(0, "scratch/_s0930b")
from targets import IMG, TARGETS, CTRL_A
from PIL import Image, ImageChops
out = "scratch/_s0930b/preview"; os.makedirs(out, exist_ok=True)
# control A reproduced from ffeda0d2's recorded (already padded) region with no further pad
a = {"image": IMG, "region": list(CTRL_A["region"]), "scale": 3, "pad": 0}
fetch_crop(a, f"{out}/ctrlA.jpg")
old = Image.open("scratch/vision_test/engine/r0612_20260930_065644/c1.jpg").convert("L")
new = Image.open(f"{out}/ctrlA.jpg").convert("L")
print("ctrlA size old/new", old.size, new.size,
      "max px diff", ImageChops.difference(old, new).getextrema() if old.size == new.size else "n/a")
b = {"image": IMG, "region": [1245, 692, 135, 55], "scale": 3, "pad": 12}
fetch_crop(b, f"{out}/ctrlB.jpg"); print("ctrlB read region", b["region"])
for t in TARGETS:
    s = {"image": IMG, "region": list(t["region"]), "scale": t["scale"], "pad": t["pad"]}
    fetch_crop(s, f"{out}/{t['id']}.jpg")
    im = Image.open(f"{out}/{t['id']}.jpg")
    print(t["id"], "read", s["region"], "out px", im.size)
