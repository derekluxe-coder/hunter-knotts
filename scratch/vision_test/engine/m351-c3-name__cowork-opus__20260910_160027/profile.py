import os
from PIL import Image, ImageFilter

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def flatten(im, bgr):
    bg = im.filter(ImageFilter.GaussianBlur(radius=bgr))
    px = im.load(); bx = bg.load(); w,h = im.size
    out = Image.new("L",(w,h)); op = out.load()
    for y in range(h):
        for x in range(w):
            b = bx[x,y] or 1
            v = int(px[x,y]*255.0/b)
            op[x,y] = 255 if v>255 else v
    return out

src = Image.open(os.path.join(D,"t1.jpg")).convert("L")
W,H = src.size
nat = src.resize((W//4,H//4), Image.LANCZOS)
nw,nh = nat.size
f = flatten(nat, 4)
px = f.load()
print("native size", nw, nh)

# find the printed baseline rule row (darkest full-width row) to exclude it
rowsum = [sum(255-px[x,y] for x in range(nw)) for y in range(nh)]
rule = max(range(nh), key=lambda y: rowsum[y])
print("printed rule row =", rule)

TOP, BOT = 0, rule-1
THR = 200   # ink if value below this
cols = []
for x in range(nw):
    ink = 0; top = None; bot = None
    for y in range(TOP, BOT):
        if px[x,y] < THR:
            ink += (THR - px[x,y])
            if top is None: top = y
            bot = y
    cols.append((ink, top, bot))

print("x : ink : topRow : botRow")
for x in range(nw):
    ink, top, bot = cols[x]
    bar = "#" * min(40, ink//120)
    print("%3d %6d %4s %4s %s" % (x, ink, top, bot, bar))
