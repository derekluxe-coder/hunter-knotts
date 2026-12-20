import os, sys
from PIL import Image
d = r"C:\users\derek\hunter-knotts\scratch\_s22\montgomery_archibald_1812"
out = r"C:\users\derek\hunter-knotts\scratch\_s22\view"
os.makedirs(out, exist_ok=True)
# args: name x0frac y0frac x1frac y1frac tag
name, x0, y0, x1, y1, tag = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
im = Image.open(os.path.join(d, name)); im.load()
w, h = im.size
box = (int(w*x0), int(h*y0), int(w*x1), int(h*y1))
c = im.crop(box)
cw, ch = c.size
s = 1500.0 / max(cw, ch)
if s > 1:
    c = c.resize((int(cw*s), int(ch*s)), Image.LANCZOS)
elif s < 1:
    c = c.resize((int(cw*s), int(ch*s)), Image.LANCZOS)
o = os.path.join(out, name.replace(".jpg", "_%s.jpg" % tag))
c.convert("RGB").save(o, quality=95)
print(o, c.size, "from box", box, "of", (w, h))
