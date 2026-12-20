"""Cut a control-card candidate from INK and measure its CLEARANCE.

Two lessons from this project's own record are built in:

  1. Edge-ink fractions measure THE CROP, NOT THE SEGMENTATION (22.23(5)) -- a
     card can read 0.0000 on all four edges and still be a mutilated fragment,
     because the clipping happened when the word was chosen. So the measure
     here is CLEARANCE: the distance from the word's own ink box to the nearest
     FOREIGN ink on each side.
  2. Derive the ink threshold from the WHOLE PAGE, never from the card's own
     neighbourhood (22.23(5)) -- a bright card's local histogram reads parchment
     texture as ink.

    python scratch/_s18/cut_ctrl.py <frame> <name> x0 y0 x1 y1
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

frame, name = sys.argv[1], sys.argv[2]
sx0, sy0, sx1, sy1 = (int(v) for v in sys.argv[3:7])

im = Image.open(frame)
g = np.asarray(im.convert("L")).astype(np.int16)

# page-wide ink threshold, taken over the PAPER only
bright = g > 140
colb, rowb = bright.mean(axis=0), bright.mean(axis=1)
pc = np.where(colb > 0.45)[0]
pr = np.where(rowb > 0.45)[0]
paper = g[pr.min():pr.max(), pc.min():pc.max()]


def otsu(vals):
    """Otsu's threshold over the paper's own histogram.

    A percentile was tried first and was wrong: the 4th percentile of a scan
    whose paper sits at 252 lands at 15, which keeps only the darkest stroke
    cores -- 276 ink pixels for a whole word -- and then reports a clearance of
    1 px against its own noise. Otsu splits paper from ink where the histogram
    actually separates, so the ink box is the whole stroke.
    """
    hist = np.bincount(vals.ravel().clip(0, 255), minlength=256).astype(float)
    total = hist.sum()
    omega = np.cumsum(hist) / total
    mu = np.cumsum(hist * np.arange(256)) / total
    mu_t = mu[-1]
    denom = omega * (1 - omega)
    denom[denom == 0] = 1e-9
    sigma_b = (mu_t * omega - mu) ** 2 / denom
    return int(np.argmax(sigma_b))


THR = otsu(paper)
print(f"page ink threshold {THR} (Otsu; paper median {int(np.median(paper))})")

ink = g < THR

# tighten the requested window onto the word's own ink
win = ink[sy0:sy1, sx0:sx1]
cols = np.where(win.sum(axis=0) > 0)[0]
rows = np.where(win.sum(axis=1) > 0)[0]
if not len(cols) or not len(rows):
    print("NO INK in window")
    sys.exit(1)
wx0, wx1 = sx0 + cols.min(), sx0 + cols.max() + 1
wy0, wy1 = sy0 + rows.min(), sy0 + rows.max() + 1
print(f"word ink box  x {wx0}-{wx1}  y {wy0}-{wy1}   ({wx1-wx0} x {wy1-wy0})")

# 17 Sep: THIS CHECK EXISTS BECAUSE THE FIRST VERSION COULD ONLY ANSWER ONE WAY.
# If the window's ink reaches its own edge, the "word ink box" degenerates to
# the window, every pixel counts as the word's own, and the foreign-ink figure
# is 0.00% by construction -- which is what it reported for a card the eye then
# showed carrying a descender from the line above and an ascender from below.
# A metric that cannot fail is not a metric (22.23(11b), 22.23(7)).
touch = []
if cols.min() == 0:
    touch.append("left")
if cols.max() == win.shape[1] - 1:
    touch.append("right")
if rows.min() == 0:
    touch.append("top")
if rows.max() == win.shape[0] - 1:
    touch.append("bottom")
if touch:
    print(f"!! INK REACHES THE WINDOW EDGE on: {', '.join(touch)}")
    print("!! The ink box is the window, so clearance and foreign-ink below are")
    print("!! MEANINGLESS. Widen the window, or -- if widening pulls in a")
    print("!! neighbouring line -- this word cannot be isolated by a rectangle.")
    print("!! VERDICT: NOT A CONTROL CARD.")

# CLEARANCE: scan outward from the ink box for the nearest foreign ink
def clear_left(lim=260):
    for d in range(1, lim):
        if ink[wy0:wy1, wx0 - d].any():
            return d
    return lim

def clear_right(lim=260):
    for d in range(1, lim):
        if ink[wy0:wy1, wx1 + d].any():
            return d
    return lim

def clear_up(lim=260):
    for d in range(1, lim):
        if ink[wy0 - d, wx0:wx1].any():
            return d
    return lim

def clear_down(lim=260):
    for d in range(1, lim):
        if ink[wy1 + d, wx0:wx1].any():
            return d
    return lim

cl, cr, cu, cd = clear_left(), clear_right(), clear_up(), clear_down()
print(f"CLEARANCE  left {cl}  right {cr}  up {cu}  down {cd}   min {min(cl,cr,cu,cd)}")

# pad to half the clearance on each side, so no neighbour can enter
pl, pr_, pu, pd = cl // 2, cr // 2, cu // 2, cd // 2
box = (wx0 - pl, wy0 - pu, wx1 + pr_, wy1 + pd)
card = im.crop(box)
out = Path("scratch/_s18/ctrl")
out.mkdir(parents=True, exist_ok=True)
card.save(out / f"{name}.png")
big = card.resize((card.width * 6, card.height * 6), Image.LANCZOS)
big.save(out / f"{name}_x6.png")

# foreign ink inside the card = any ink outside the word's own box
sub = ink[box[1]:box[3], box[0]:box[2]]
own = np.zeros_like(sub)
own[(wy0 - box[1]):(wy1 - box[1]), (wx0 - box[0]):(wx1 - box[0])] = 1
foreign = int((sub & (own == 0)).sum())
total = int(sub.sum())
print(f"card box {box}  size {card.size}")
print(f"foreign ink {foreign} px of {total} ({100.0*foreign/max(total,1):.2f}%)")
for tag, arr in (("top", sub[0]), ("bottom", sub[-1]),
                 ("left", sub[:, 0]), ("right", sub[:, -1])):
    print(f"  edge {tag:6s} ink px: {int(arr.sum())}")
print(f"wrote {out / (name + '_x6.png')}  -- CONFIRM BY EYE BEFORE USE")
