import os, glob, json
from PIL import Image
d = r"C:\users\derek\hunter-knotts\scratch\_s22\montgomery_archibald_1812"
files = sorted(glob.glob(os.path.join(d, "*.jpg")))
print("JPEG count:", len(files))
bad = []
for f in files:
    try:
        im = Image.open(f)
        im.load()
        print(os.path.basename(f), im.size, im.mode, os.path.getsize(f))
    except Exception as e:
        bad.append((f, repr(e)))
        print("FAIL", f, e)
print("BAD:", bad)
mf = os.path.join(d, "_manifest.json")
if os.path.exists(mf):
    j = json.load(open(mf, encoding="utf-8"))
    print("MANIFEST TYPE:", type(j))
    s = json.dumps(j)[:3000]
    print(s)
