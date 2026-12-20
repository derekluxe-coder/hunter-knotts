"""Re-derive foreign_ink_pct for the 17 Sep control and the 14 Sep step-1 card.

Question under test: is the repo's `foreign_ink_pct` a fraction of the CARD
AREA (reviewer's assumption) or a fraction of the INK IN THE CARD (the
definition in cut_controls_13sep.foreign_fraction)?
"""
import numpy as np
import cv2
from PIL import Image


def page_thr(path):
    g = np.asarray(Image.open(path).convert("L")).astype(np.int16)
    H, W = g.shape
    bright = g > 120
    cx = np.nonzero(bright.sum(axis=0) > H * 0.3)[0]
    ry = np.nonzero(bright.sum(axis=1) > W * 0.3)[0]
    PX1, PY1, PX2, PY2 = int(cx.min()), int(ry.min()), int(cx.max()), int(ry.max())
    level = int(np.median(g[PY1:PY2, PX1:PX2]))
    return g, max(55, level - 60), level, (PX1, PY1, PX2, PY2)


def report(stem, box, thr_override=None, kernel=(3, 17)):
    path = f"scratch/matricula/{stem}.jpg"
    g, thr, level, pg = page_thr(path)
    if thr_override:
        thr = thr_override
    x, y, w, h = box
    ink = (g < thr).astype(np.uint8)
    d = cv2.dilate(ink, np.ones(kernel, np.uint8), 1)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
    sub_ink = ink[y:y + h, x:x + w] > 0
    sub_lab = lab[y:y + h, x:x + w]
    tot = int(sub_ink.sum())
    # dominant blob = the labelled word component owning the most ink in the card
    best_lab, best_own = None, 0
    for li in np.unique(sub_lab[sub_ink]):
        if li == 0:
            continue
        own = int(((sub_lab == li) & sub_ink).sum())
        if own > best_own:
            best_lab, best_own = int(li), own
    foreign = tot - best_own
    print(f"\n{stem} box {box}  page median {level}  thr<{thr}  kernel {kernel}")
    print(f"  card area          = {w*h} px")
    print(f"  total ink in card  = {tot} px")
    print(f"  dominant word ink  = {best_own} px")
    print(f"  FOREIGN ink        = {foreign} px")
    print(f"  foreign / ink      = {100.0*foreign/tot:.4f} %   <- repo definition")
    print(f"  foreign / area     = {100.0*foreign/(w*h):.4f} %   <- reviewer's reading")
    print(f"  reviewer: 0.29% of area would be {0.0029*w*h:.1f} px")


report("03160_08_0029", (2260, 538, 189, 64))
report("03160_08_0027", (2229, 887, 166, 58))
