#!/usr/bin/env python
"""Adjudicate the blind reader's dissent on step 1's new control card.

I eye-confirmed the card as 'Dominico'. cowork-opus, reading it blind, reported
'Domini' -- and did NOT do so lazily: it said its first impression was
'Dominico', set that aside, counted seven baseline minims after 'Do', found the
mark above to be a DETACHED i-dot rather than an ascender, and reported no
closed round letter after the final minim.

The record's rule is that a blind reader can dissent and be wrong, and that
THE DOCUMENT'S OWN ARITHMETIC IS THE TIE-BREAKER -- not my authority as the one
who wrote the expect. So this measures the ink instead of arguing about it.

THE DECISIVE TEST: 'Dominico' ends in a closed 'o'; 'Domini' ends in an open
terminal flourish. A closed letter encloses background, i.e. it makes a HOLE.
Count the holes and where they sit:
    Dominico -> holes at D (bowl), o (2nd letter), o (final)   = 3, rightmost near the end
    Domini   -> holes at D (bowl), o (2nd letter)              = 2, rightmost early
Also counts baseline minima independently of the reader's count.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

CARD = "scratch/mcp_crops/ctrl_20260914_194511_00.jpg"
img = Image.open(CARD).convert("L")
a = np.asarray(img)
H, W = a.shape
print(f"card {W}x{H}")

thr = 110
ink = a < thr
# keep only the word body: drop small specks and anything not connected to the
# largest component's line band
lab, n = ndimage.label(ink, structure=np.ones((3, 3), int))
sz = ndimage.sum(ink, lab, range(1, n + 1))
print(f"{n} components; sizes {sorted(sz.astype(int), reverse=True)[:8]}")
main = int(np.argmax(sz)) + 1
body = lab == main
ys, xs = np.nonzero(body)
print(f"main body: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}, "
      f"{body.sum()} px")

# ---- HOLES: background fully enclosed by the word body ----------------------
filled = ndimage.binary_fill_holes(body)
holes = filled & ~body
hl, hn = ndimage.label(holes, structure=np.ones((3, 3), int))
hsz = ndimage.sum(holes, hl, range(1, hn + 1))
real = [(i + 1, int(hsz[i])) for i in range(hn) if hsz[i] >= 25]
print(f"\nenclosed holes >=25px: {len(real)}")
for hid, s in sorted(real, key=lambda t: -t[1]):
    hy, hx = np.nonzero(hl == hid)
    print(f"  hole {s:5d} px  x {hx.min():4d}-{hx.max():4d}  "
          f"y {hy.min():3d}-{hy.max():3d}   centre x={int(hx.mean()):4d} "
          f"({100*hx.mean()/W:.0f}% across the card)")

# ---- MINIMA: count baseline downstroke feet independently --------------------
x0, x1 = xs.min(), xs.max()
bottom = []
for x in range(x0, x1 + 1):
    col = np.nonzero(body[:, x])[0]
    bottom.append(col.max() if col.size else -1)
bottom = np.array(bottom, dtype=float)
valid = bottom > 0
b = bottom.copy()
b[~valid] = np.nan
feet = []
for i in range(3, len(b) - 3):
    w = b[i - 3:i + 4]
    if np.isnan(w).any():
        continue
    if b[i] == np.nanmax(w) and b[i] >= np.nanmedian(b[valid]):
        if not feet or (x0 + i) - feet[-1] > 25:
            feet.append(x0 + i)
print(f"\nbaseline feet (downstrokes) at x: {feet}")
print(f"  count = {len(feet)}")

# ---- right end: is there ink forming a closed shape after the last minim? ----
if feet:
    tail = body[:, feet[-1]:]
    ty, tx = np.nonzero(tail)
    if tx.size:
        print(f"\nafter the last foot (x>={feet[-1]}): ink spans "
              f"x +{tx.min()}..+{tx.max()}, y {ty.min()}-{ty.max()}")
        tfill = ndimage.binary_fill_holes(tail)
        th_ = tfill & ~tail
        tl, tn = ndimage.label(th_, structure=np.ones((3, 3), int))
        tsz = ndimage.sum(th_, tl, range(1, tn + 1)) if tn else []
        big = [int(s) for s in tsz if s >= 25]
        print(f"  enclosed holes in the tail: {len(big)}  {big}")
        print("  a final 'o' would enclose a hole here; a flourish encloses none")

for x0c, x1c, tag in ((int(W * 0.55), W, "right"), (0, int(W * 0.45), "left")):
    crop = img.crop((x0c, 0, x1c, H)).resize(((x1c - x0c) * 2, H * 2), Image.LANCZOS)
    out = f"scratch/prep_de/_adjudicate_{tag}_14sep.jpg"
    crop.save(out, quality=97)
    print(f"rendered {tag}: {out}")
