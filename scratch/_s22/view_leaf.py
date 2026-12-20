import os, sys
from PIL import Image
OUT = "scratch/_s22/jess/ia_img"
for leaf in (18, 24, 32, 33):
    src = os.path.join(OUT, "leaf%02d_iiif.jpg" % leaf)
    if not os.path.exists(src):
        continue
    im = Image.open(src).convert("L")
    w, h = im.size
    # ink profile: fraction of dark pixels per horizontal band
    import numpy as np
    a = np.asarray(im)
    dark = (a < 160).mean(axis=1)
    bands = []
    n = 20
    for i in range(n):
        s = int(h * i / n); e = int(h * (i + 1) / n)
        bands.append(round(float(dark[s:e].mean()), 4))
    print("leaf %2d size=%s ink-by-band:" % (leaf, im.size))
    print("   ", bands)
    small = im.resize((w // 2, h // 2), Image.LANCZOS)
    small.save(os.path.join(OUT, "leaf%02d_small.png" % leaf))
