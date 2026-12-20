import os
from PIL import Image
OUT = "scratch/_s22/jess/ia_img"
src = os.path.join(OUT, "leaf32_iiif.jpg")
im = Image.open(src)
print("src", im.size, im.mode)
w, h = im.size
# bottom third of page, where HUNTER HENRY (A-304) sits
box = (0, int(h * 0.58), w, int(h * 0.95))
c = im.crop(box)
c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
d = os.path.join(OUT, "leaf32_hunter_x3.png")
c.save(d)
print("saved", d, c.size)

# also full page upscaled x2 for context
c2 = im.resize((w * 2, h * 2), Image.LANCZOS)
d2 = os.path.join(OUT, "leaf32_full_x2.png")
c2.save(d2)
print("saved", d2, c2.size)
