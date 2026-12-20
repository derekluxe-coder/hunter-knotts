import os
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
SRC = os.path.join("scratch", "_s22", "wv", "863796_00444.jpg")
D = os.path.join("scratch", "_s22", "wv")
im = Image.open(SRC)
w, h = im.size
print("full", im.size)

# overview was 1500x1428 -> scale 2.984
SX = w / 1500.0
SY = h / 1428.0


def crop(name, x0, y0, x1, y1, scale=3):
    box = (int(x0 * SX), int(y0 * SY), int(x1 * SX), int(y1 * SY))
    c = im.crop(box)
    c = ImageOps.autocontrast(c)
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    p = os.path.join(D, name)
    c.save(p)
    print(name, "box", box, "->", c.size)


# The Filinda Jones entry (overview coords ~ y 560..645, x 195..670)
crop("e_filinda.png", 190, 555, 680, 650, 3)
# left page top block for context/page number
crop("e_leftpage_top.png", 110, 170, 690, 480, 2)
# left page lower block
crop("e_leftpage_low.png", 190, 645, 690, 1000, 2)
