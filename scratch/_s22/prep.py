import os, sys
from PIL import Image, ImageOps

src = sys.argv[1]
dst = sys.argv[2]
maxdim = int(sys.argv[3]) if len(sys.argv) > 3 else 1600
im = Image.open(src)
im.load()
im = ImageOps.exif_transpose(im)
if im.mode != "L":
    im = im.convert("L")
im = ImageOps.autocontrast(im, cutoff=1)
w, h = im.size
s = min(1.0, float(maxdim) / max(w, h))
if s < 1.0:
    im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
im.save(dst, quality=95)
print(src, "->", dst, im.size, im.mode)
