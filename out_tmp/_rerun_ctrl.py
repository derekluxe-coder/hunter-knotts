"""Find control-grade single words on a Kurrent frame that has no PAGE XML.

22.20(4)'s prescription for step 2's missing second control: cut it from a
DIFFERENT frame in the same register series and the same hand, and prefer a
frame with NO local transcript or PAGE XML so the expect must come from ink
alone (22.15(a)). 03160_08_0026/0028/0029 are exactly that - same volume, same
scribal period, and scratch/tk_results holds XML for 0023/0024 ONLY.

Ranking is by CLEARANCE: the distance from the word's own ink box to the
nearest foreign ink on each of the four sides. That is the property a control
needs and the property the edge-ink metric kept failing to measure (it scores
the crop, not the segmentation - it passed a mutilated card at 0.000 on all
four sides earlier today).

Nothing here stamps anything. It writes a contact sheet for the eye.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

STEM = sys.argv[1] if len(sys.argv) > 1 else "03160_08_0028"
SRC = f"scratch/matricula/{STEM}.jpg"
OUT = f"out_tmp/_REVERIFY_{STEM}"
REACH = 60
os.makedirs(OUT, exist_ok=True)

im = Image.open(SRC).convert("L")
g = np.asarray(im).astype(np.int16)
H, W = g.shape
# the parchment sits inside a dark scanner surround: find the page first
bright = g > 120
cx = np.nonzero(bright.sum(axis=0) > H * 0.3)[0]
ry = np.nonzero(bright.sum(axis=1) > W * 0.3)[0]
PX1, PY1, PX2, PY2 = int(cx.min()), int(ry.min()), int(cx.max()), int(ry.max())
page = g[PY1:PY2, PX1:PX2]
level = int(np.median(page))
THR = max(55, level - 60)
ink = (page < THR).astype(np.uint8)
print(f"{SRC} {W}x{H}  page [{PX1},{PY1},{PX2},{PY2}]  parchment {level}  ink<{THR}")

# group letters into words: wide, short kernel (joins letters, not lines)
d = cv2.dilate(ink, np.ones((3, 17), np.uint8), iterations=1)
n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
inkb = ink > 0

recs = []
for i in range(1, n):
    x, y, w, h, area = stats[i]
    if not (60 <= w <= 420 and 22 <= h <= 130):
        continue
    own = (lab == i) & inkb
    ys, xs = np.nonzero(own)
    if len(xs) < 150:
        continue
    ax1, ay1 = int(xs.min()), int(ys.min())
    ax2, ay2 = int(xs.max()) + 1, int(ys.max()) + 1
    foreign = inkb & ~own
    cl = {}
    for side in ("top", "bottom", "left", "right"):
        dd = REACH
        for k in range(1, REACH + 1):
            try:
                hit = (foreign[ay1 - k, ax1:ax2].any() if side == "top" else
                       foreign[ay2 + k, ax1:ax2].any() if side == "bottom" else
                       foreign[ay1:ay2, ax1 - k].any() if side == "left" else
                       foreign[ay1:ay2, ax2 + k].any())
            except IndexError:
                break
            if hit:
                dd = k - 1
                break
        cl[side] = dd
    recs.append(dict(box=[PX1 + ax1, PY1 + ay1, PX1 + ax2, PY1 + ay2],
                     size=[ax2 - ax1, ay2 - ay1], ink_px=int(own.sum()),
                     clearance=cl, min_clear=min(cl.values())))

recs.sort(key=lambda r: (-r["min_clear"], -r["ink_px"]))
print(f"{len(recs)} word-shaped candidates; top by clearance:\n")
keep = recs[:16]
for j, r in enumerate(keep):
    b, c = r["box"], r["clearance"]
    pad = max(6, min(16, r["min_clear"] // 2))
    card = im.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
    card.resize((card.width * 5, card.height * 5),
                Image.LANCZOS).save(f"{OUT}/c{j:02d}_x5.png")
    print(f" c{j:02d} box({b[0]:4d},{b[1]:4d},{b[2]:4d},{b[3]:4d}) "
          f"{r['size'][0]:3d}x{r['size'][1]:3d} ink{r['ink_px']:5d} "
          f"minclr{r['min_clear']:3d}  t{c['top']:3d} b{c['bottom']:3d} "
          f"l{c['left']:3d} r{c['right']:3d}  pad{pad}")

# contact sheet so the eye sees them together
cols, cw, ch = 4, 560, 170
rows = (len(keep) + cols - 1) // cols
sheet = Image.new("L", (cols * cw, rows * ch), 255)
for j, r in enumerate(keep):
    b = r["box"]
    pad = max(6, min(16, r["min_clear"] // 2))
    card = im.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
    s = min((cw - 20) / card.width, (ch - 30) / card.height)
    card = card.resize((max(1, int(card.width * s)), max(1, int(card.height * s))),
                       Image.LANCZOS)
    sheet.paste(card, ((j % cols) * cw + 10, (j // cols) * ch + 20))
sheet.save(f"{OUT}/_contact.png")
json.dump(keep, open(f"{OUT}/candidates.json", "w"), indent=1)
print(f"\ncontact sheet {OUT}/_contact.png — NOTHING STAMPED, eye required.")
