"""Split each captured spread at the MEASURED gutter, not an eyeballed one.

The first split was cut 72-80 px short of the gutter, which risked clipping
line-ends on the left leaves. The gutter is located from the page's own
darkness profile and the crops are regenerated from it.
"""
import numpy as np
from PIL import Image

SPREADS = {
    "f167": {"left": ("p304", 304), "right": ("p305", 305)},
    "f168": {"left": ("p306", 306), "right": ("p307", None)},
}

for fname, sides in SPREADS.items():
    src = f"scratch/_hw1810/{fname}.jpg"
    im = Image.open(src)
    g = np.array(im.convert("L"))
    h, w = g.shape
    mid = g[:, int(w * 0.40):int(w * 0.60)].mean(axis=0)
    gutter = int(w * 0.40) + int(np.argmin(mid))
    print(f"{fname}: size={im.size} gutter={gutter}")

    left = im.crop((0, 0, gutter, h))
    right = im.crop((gutter, 0, w, h))
    for side, img in (("left", left), ("right", right)):
        tag, _pageno = sides[side]
        out = f"scratch/_hw1810/{tag}_page.jpg"
        img.save(out, quality=96, subsampling=0)
        print(f"   {tag}: {img.size} -> {out}")
        view = img.resize((img.width // 2, img.height // 2), Image.LANCZOS)
        view.save(f"scratch/_hw1810/{tag}_page_view.png")
