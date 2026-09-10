import os, sys
from PIL import Image, ImageFilter

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def flatten(im, bgr):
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

name, l, t, r, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
src = Image.open(os.path.join(D, name + ".jpg")).convert("L")
W, H = src.size
cr0 = src.crop((int(l*W), int(t*H), int(r*W), int(b*H)))
cw, ch = cr0.size

panels = []
for bgr, gv in [(6, 2.0), (10, 2.5), (20, 3.0), (40, 3.5)]:
    p = gamma(flatten(cr0, bgr), gv)
    panels.append(p)

s = 1
while cw*(s+1) <= 2000 and ch*(s+1)*len(panels) <= 2400:
    s += 1
pw, ph = cw*s, ch*s
sheet = Image.new("L", (pw, ph*len(panels) + 8*(len(panels)-1)), 255)
for i, p in enumerate(panels):
    big = p.resize((pw, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3*s, percent=130, threshold=1))
    sheet.paste(big, (0, i*(ph+8)))
sheet.save(os.path.join(D, out + ".png"))
print(out, sheet.size, "scale", s)
