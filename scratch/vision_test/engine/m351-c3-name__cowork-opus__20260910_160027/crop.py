import os, sys
from PIL import Image, ImageOps, ImageFilter

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def stretch(g, lo_pct, hi_pct):
    h = g.histogram(); n = sum(h)
    lo_t = n*lo_pct/100.0; hi_t = n*hi_pct/100.0
    c=0; lo=0
    for i,v in enumerate(h):
        c+=v
        if c>=lo_t: lo=i; break
    c=0; hi=255
    for i,v in enumerate(h):
        c+=v
        if c>=hi_t: hi=i; break
    if hi<=lo: hi=lo+1
    return g.point([max(0,min(255,int((i-lo)*255.0/(hi-lo)))) for i in range(256)])

# name, (l,t,r,b) fractions of orig, scale, out
JOBS = [
    ("c2", (0.10,0.05,1.00,0.90), 8, "c2_zoom"),
    ("c3", (0.05,0.05,1.00,0.95), 8, "c3_zoom"),
    ("c1", (0.10,0.10,0.60,0.90), 6, "c1_left"),
    ("c1", (0.15,0.10,0.62,0.90), 6, "c1_mid"),
    ("t1", (0.10,0.00,0.45,0.80), 6, "t1_left"),
    ("t1", (0.38,0.00,0.72,0.85), 6, "t1_given"),
    ("t1", (0.65,0.00,1.00,0.85), 6, "t1_right"),
]

for name, box, s, out in JOBS:
    im = Image.open(os.path.join(D, name+".jpg")).convert("L")
    w,h = im.size
    l,t,r,b = int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)
    cr = im.crop((l,t,r,b))
    cw,ch = cr.size
    sc = s
    while cw*sc > 4200 or ch*sc > 4200:
        sc -= 1
    big = cr.resize((cw*sc, ch*sc), Image.LANCZOS)
    a = stretch(big, 0.3, 97.0)
    a = a.filter(ImageFilter.UnsharpMask(radius=8, percent=180, threshold=1))
    a.save(os.path.join(D, out+".png"))
    print(out, big.size, "scale", sc)
print("ok")
