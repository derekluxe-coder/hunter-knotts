"""Segment page 306 into text lines and report each line's pixel band.

Used to aim control-word crops and the target band by the page's own ink,
so the regions handed to the engine are measured rather than estimated.
"""
import numpy as np
from PIL import Image

SRC = "snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p306_heirs_signature_probate.jpg"
im = Image.open(SRC).convert("L")
a = np.array(im)
h, w = a.shape
print("page", (w, h))

# Ignore the dark binding strip on the left and the gutter shadow on the right.
body = a[:, 150:w - 60]
ink = (body < 130).astype(int)
rows = ink.sum(axis=1)

lines = []
cur = None
for y, v in enumerate(rows):
    if v > 6 and cur is None:
        cur = y
    elif v <= 6 and cur is not None:
        if (y - cur) >= 12:
            lines.append((cur, y))
        cur = None
if cur is not None:
    lines.append((cur, h))

print("lines:", len(lines))
for i, (y0, y1) in enumerate(lines):
    seg = ink[y0:y1, :]
    cols = seg.sum(axis=0)
    nz = np.nonzero(cols > 0)[0]
    x0 = 150 + int(nz.min()) if len(nz) else 0
    x1 = 150 + int(nz.max()) if len(nz) else 0
    print(f"  line {i:2d}  y {y0:4d}-{y1:4d} (h{y1-y0:3d})  x {x0:4d}-{x1:4d}")
