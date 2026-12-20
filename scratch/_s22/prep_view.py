import os, sys
from PIL import Image
d = r"C:\users\derek\hunter-knotts\scratch\_s22\montgomery_archibald_1812"
out = r"C:\users\derek\hunter-knotts\scratch\_s22\view"
os.makedirs(out, exist_ok=True)
for name in sys.argv[1:]:
    p = os.path.join(d, name)
    im = Image.open(p)
    im.load()
    w, h = im.size
    # downscale longest side to 1600 for a readable full-page view
    s = 1500.0 / max(w, h)
    if s < 1:
        im2 = im.resize((int(w*s), int(h*s)), Image.LANCZOS)
    else:
        im2 = im
    o = os.path.join(out, name.replace(".jpg", "_full.jpg"))
    im2.convert("RGB").save(o, quality=92)
    print(o, im2.size, "orig", (w, h))
