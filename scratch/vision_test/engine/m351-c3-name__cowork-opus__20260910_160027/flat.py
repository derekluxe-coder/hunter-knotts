import os
from PIL import Image, ImageFilter, ImageChops
import math

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def flatten(im, bgr=18):
    """divide by heavily blurred background -> pale ink pops, paper goes white"""
    bg = im.filter(ImageFilter.GaussianBlur(radius=bgr))
    px = im.load(); bx = bg.load()
    w, h = im.size
    out = Image.new("L", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            b = bx[x, y]
            if b < 1:
                b = 1
            v = int(px[x, y] * 255.0 / b)
            op[x, y] = 255 if v > 255 else v
    return out

def gamma(im, g):
    return im.point([max(0, min(255, int(255.0 * ((i / 255.0) ** g)))) for i in range(256)])

for name in ["c1", "c2", "c3", "t1"]:
    im = Image.open(os.path.join(D, name + ".jpg")).convert("L")
    f = flatten(im, 16)
    # gamma < 1 darkens midtones (pale ink), keeps paper near white
    g = gamma(f, 2.2)
    w, h = f.size
    s = max(1, min(5, 5000 // w))
    big = g.resize((w * s, h * s), Image.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=4 * s, percent=120, threshold=1))
    big.save(os.path.join(D, name + "_FLAT.png"))
    print(name, "flat", big.size)
print("ok")
