"""Does the word's own ink component actually fit inside the card at THR=151?"""
import cv2
import numpy as np
from PIL import Image

im = Image.open("scratch/matricula/03160_08_0029.jpg").convert("L")
g = np.asarray(im).astype(np.int16)
H, W = g.shape
bright = g > 120
cx = np.nonzero(bright.sum(axis=0) > H * 0.3)[0]
ry = np.nonzero(bright.sum(axis=1) > W * 0.3)[0]
PX1, PY1, PX2, PY2 = int(cx.min()), int(ry.min()), int(cx.max()), int(ry.max())
page = g[PY1:PY2, PX1:PX2]
level = int(np.median(page))
THR = max(55, level - 60)
ink = (page < THR).astype(np.uint8)
inkb = ink > 0

# reproduce the tool's word grouping
d = cv2.dilate(ink, np.ones((3, 17), np.uint8), iterations=1)
n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)

CARD = (2260, 538, 189, 64)          # manifest 'native'
cx0, cy0, cw, ch = CARD
cx1, cy1 = cx0 + cw, cy0 + ch
TARGET = [2272, 550, 2437, 590]      # candidates.json box for the picked word

print(f"page level={level}  THR={THR}")
print(f"card native x[{cx0},{cx1}) y[{cy0},{cy1})")

# find the component whose ink box matches the target
best = None
for i in range(1, n):
    own = (lab == i) & inkb
    ys, xs = np.nonzero(own)
    if len(xs) < 150:
        continue
    b = [PX1 + int(xs.min()), PY1 + int(ys.min()),
         PX1 + int(xs.max()) + 1, PY1 + int(ys.max()) + 1]
    if b == TARGET:
        best = (i, own, b)
        break

i, own, b = best
print(f"matched component {i}: ink box {b}  ({b[2]-b[0]}x{b[3]-b[1]}) "
      f"ink_px={int(own.sum())}")
inside = (b[0] >= cx0 and b[1] >= cy0 and b[2] <= cx1 and b[3] <= cy1)
print(f"word ink box entirely inside the card? {inside}  "
      f"(slack L{b[0]-cx0} T{b[1]-cy0} R{cx1-b[2]} B{cy1-b[3]})")

# how much of the WORD's ink would be lost by the card crop? must be 0
ys, xs = np.nonzero(own)
ax, ay = xs + PX1, ys + PY1
lost = int(((ax < cx0) | (ax >= cx1) | (ay < cy0) | (ay >= cy1)).sum())
print(f"word ink pixels falling OUTSIDE the card: {lost} of {len(ax)}  "
      f"-> nothing clipped: {lost == 0}")

# any FOREIGN ink inside the card at all?
foreign = inkb & ~own
fy, fx = np.nonzero(foreign)
afx, afy = fx + PX1, fy + PY1
inb = (afx >= cx0) & (afx < cx1) & (afy >= cy0) & (afy < cy1)
print(f"FOREIGN ink pixels inside the card at THR={THR}: {int(inb.sum())}")
