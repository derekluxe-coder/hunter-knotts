import os
from PIL import Image, ImageFilter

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

JOBS = [
    # c2 is 568x252
    ("c2", (0.14,0.05,0.48,0.95), "c2_p1_cap"),
    ("c2", (0.36,0.05,0.70,0.95), "c2_p2_mid"),
    ("c2", (0.60,0.02,1.00,0.95), "c2_p3_end"),
]
for name, box, out in JOBS:
    im = Image.open(os.path.join(D, name+".jpg")).convert("L")
    w,h = im.size
    cr = im.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    cw,ch = cr.size
    sc = 1
    while (cw*(sc+1) <= 2400) and (ch*(sc+1) <= 2400):
        sc += 1
    big = cr.resize((cw*sc, ch*sc), Image.LANCZOS)
    a = stretch(big, 0.3, 96.0)
    a = a.filter(ImageFilter.UnsharpMask(radius=10, percent=200, threshold=1))
    a.save(os.path.join(D, out+".png"))
    print(out, big.size, sc)
