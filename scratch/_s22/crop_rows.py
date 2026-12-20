import os, sys
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
D = os.path.join("scratch", "_s22", "wv")

fn = sys.argv[1]
y0f, y1f = float(sys.argv[2]), float(sys.argv[3])   # fractions of height
tag = sys.argv[4]
x0f = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
x1f = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 2.0

im = Image.open(os.path.join(D, fn))
w, h = im.size
box = (int(x0f * w), int(y0f * h), int(x1f * w), int(y1f * h))
c = im.crop(box)
c = ImageOps.autocontrast(c)
c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
p = os.path.join(D, "row_%s.png" % tag)
c.save(p)
print(fn, im.size, "box", box, "->", c.size, p)
