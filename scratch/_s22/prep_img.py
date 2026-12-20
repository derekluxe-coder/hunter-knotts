import os
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
SRC = os.path.join("scratch", "_s22", "wv", "863796_00444.jpg")
D = os.path.join("scratch", "_s22", "wv")

im = Image.open(SRC)
print("SRC", im.size, im.mode, "bytes", os.path.getsize(SRC))

# full-page overview
ov = im.copy()
ov.thumbnail((1500, 1500))
ov = ImageOps.autocontrast(ov)
ov.save(os.path.join(D, "ov_full.png"))
print("overview", ov.size)

# halves, top/bottom, autocontrast, at readable scale
w, h = im.size
for name, box in [("top", (0, 0, w, h // 2)),
                  ("bot", (0, h // 2, w, h))]:
    c = im.crop(box)
    c.thumbnail((1800, 1800))
    c = ImageOps.autocontrast(c)
    c.save(os.path.join(D, "ov_%s.png" % name))
    print(name, c.size)
