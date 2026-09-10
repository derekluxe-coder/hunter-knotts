import os
from PIL import Image, ImageOps, ImageFilter

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def stretch(g, lo_pct, hi_pct):
    h = g.histogram()
    n = sum(h)
    lo_t = n * lo_pct / 100.0
    hi_t = n * hi_pct / 100.0
    c = 0
    lo = 0
    for i, v in enumerate(h):
        c += v
        if c >= lo_t:
            lo = i
            break
    c = 0
    hi = 255
    for i, v in enumerate(h):
        c += v
        if c >= hi_t:
            hi = i
            break
    if hi <= lo:
        hi = lo + 1
    lut = []
    for i in range(256):
        v = (i - lo) * 255.0 / (hi - lo)
        lut.append(max(0, min(255, int(v))))
    return g.point(lut)

for name in ["c1", "c2", "c3", "t1"]:
    p = os.path.join(D, name + ".jpg")
    im = Image.open(p).convert("L")
    w, h = im.size
    print(name, "orig", w, h)

    # variant A: 4x upscale + gentle percentile stretch + unsharp
    s = 4 if w * 4 <= 6000 else max(1, 6000 // w)
    big = im.resize((w * s, h * s), Image.LANCZOS)
    a = stretch(big, 0.4, 99.6)
    a = a.filter(ImageFilter.UnsharpMask(radius=6, percent=160, threshold=2))
    a.save(os.path.join(D, name + "_A_x%d.png" % s))

    # variant B: aggressive stretch pulling the palest ink up (dark tail only)
    b = stretch(big, 0.2, 92.0)
    b = ImageOps.autocontrast(b, cutoff=0)
    b.save(os.path.join(D, name + "_B_hard.png"))

    # variant C: inverted, so pale ink reads as light-on-dark
    c = ImageOps.invert(stretch(big, 1.0, 99.0))
    c.save(os.path.join(D, name + "_C_inv.png"))

    # variant D: very hard stretch, near-binary, to separate ink from printed rules
    d = stretch(big, 0.1, 80.0)
    d.save(os.path.join(D, name + "_D_binaryish.png"))
print("done")
