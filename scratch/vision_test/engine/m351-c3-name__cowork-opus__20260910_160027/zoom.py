import os, sys
from PIL import Image, ImageFilter

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def flatten(im, bgr=16):
    bg = im.filter(ImageFilter.GaussianBlur(radius=bgr))
    px = im.load(); bx = bg.load()
    w, h = im.size
    out = Image.new("L", (w, h)); op = out.load()
    for y in range(h):
        for x in range(w):
            b = bx[x, y] or 1
            v = int(px[x, y] * 255.0 / b)
            op[x, y] = 255 if v > 255 else v
    return out

def gamma(im, g):
    return im.point([max(0, min(255, int(255.0 * ((i / 255.0) ** g)))) for i in range(256)])

# args: name l t r b gammaval out
name, l, t, r, b, gv, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
im = Image.open(os.path.join(D, name + ".jpg")).convert("L")
w, h = im.size
im = flatten(im, 16)
im = gamma(im, gv)
cr = im.crop((int(l*w), int(t*h), int(r*w), int(b*h)))
cw, ch = cr.size
s = 1
while cw*(s+1) <= 2600 and ch*(s+1) <= 2600:
    s += 1
big = cr.resize((cw*s, ch*s), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=3*s, percent=140, threshold=1))
big.save(os.path.join(D, out + ".png"))
print(out, big.size, "scale", s)
