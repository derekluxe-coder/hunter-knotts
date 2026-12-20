"""Sweep a whole page for control-card candidates ranked by CLEARANCE.

Built because hand-picking failed twice on this page: 'Bronaugh' looked ideal
and its minimal rectangle still imported a descender from the line above and an
ascender from the line below, and line 2's only well-isolated tokens are the
testator's own name (which would prime a reader with the surname under
investigation).

Clearance = distance from a token's own ink box to the nearest FOREIGN ink, in
the token's own columns (up/down) and own rows (left/right). Printed or ruled
ink counts as foreign. The ink threshold is Otsu over the whole paper, never a
local neighbourhood (22.23(5)).

    python scratch/_s18/ctrl_sweep.py <frame> <leaf-x0> <leaf-x1>
"""
import sys

import numpy as np
from PIL import Image

frame = sys.argv[1]
LX0 = int(sys.argv[2])
LX1 = int(sys.argv[3])

im = Image.open(frame)
g = np.asarray(im.convert("L")).astype(np.int16)

bright = g > 140
rowb = bright.mean(axis=1)
pr = np.where(rowb > 0.45)[0]


def otsu(vals):
    hist = np.bincount(vals.ravel().clip(0, 255), minlength=256).astype(float)
    tot = hist.sum()
    om = np.cumsum(hist) / tot
    mu = np.cumsum(hist * np.arange(256)) / tot
    denom = om * (1 - om)
    denom[denom == 0] = 1e-9
    return int(np.argmax((mu[-1] * om - mu) ** 2 / denom))


THR = otsu(g[pr.min():pr.max(), LX0:LX1])
ink = g < THR
print(f"ink threshold {THR}")

leaf = ink[:, LX0:LX1]

# lines
rp = leaf.sum(axis=1)
lo = max(2, int(rp.max() * 0.06))
inl = rp > lo
lines = []
y = 0
while y < len(inl):
    if inl[y]:
        s = y
        while y < len(inl) and inl[y]:
            y += 1
        if y - s >= 8:
            lines.append((s, y))
    else:
        y += 1

cands = []
for li, (ys, ye) in enumerate(lines):
    band = leaf[max(0, ys - 30):ye + 30, :]
    prof = band.sum(axis=0)
    run, gap, toks = None, 0, []
    for i, v in enumerate(prof):
        if v > 0:
            run = [i, i] if run is None else [run[0], i]
            gap = 0
        else:
            if run is not None:
                gap += 1
                if gap >= 14:
                    toks.append(tuple(run))
                    run = None
                    gap = 0
    if run:
        toks.append(tuple(run))

    for (ax, bx) in toks:
        w = bx - ax + 1
        if w < 85 or w > 520:
            continue
        gx0, gx1 = ax + LX0, bx + LX0
        # the token's own ink box, measured generously then tightened
        winy0, winy1 = max(0, ys - 60), min(ink.shape[0], ye + 60)
        col = ink[winy0:winy1, gx0:gx1 + 1]
        rows = np.where(col.sum(axis=1) > 0)[0]
        if not len(rows):
            continue
        # the token's own rows = the contiguous run containing the line centre
        centre = (ys + ye) // 2 - winy0
        runs = []
        j = 0
        while j < len(rows):
            s2 = rows[j]
            while j + 1 < len(rows) and rows[j + 1] == rows[j] + 1:
                j += 1
            runs.append((s2, rows[j]))
            j += 1
        own = None
        for (s2, e2) in runs:
            if s2 <= centre <= e2:
                own = (s2, e2)
        if own is None:
            continue
        ty0, ty1 = own[0] + winy0, own[1] + winy0
        if ty1 - ty0 < 22:
            continue
        # clearance
        def cup():
            for d in range(1, 200):
                if ty0 - d < 0 or ink[ty0 - d, gx0:gx1 + 1].any():
                    return d
            return 200

        def cdn():
            for d in range(1, 200):
                if ty1 + d >= ink.shape[0] or ink[ty1 + d, gx0:gx1 + 1].any():
                    return d
            return 200

        def clf():
            for d in range(1, 200):
                if gx0 - d < LX0 or ink[ty0:ty1 + 1, gx0 - d].any():
                    return d
            return 200

        def crt():
            for d in range(1, 200):
                if gx1 + d >= LX1 or ink[ty0:ty1 + 1, gx1 + d].any():
                    return d
            return 200

        cl = (cup(), cdn(), clf(), crt())
        cands.append((min(cl), li, gx0, gx1, ty0, ty1, cl, w))

cands.sort(reverse=True)
print(f"{len(cands)} tokens measured; top 18 by minimum clearance:")
print(f"{'min':>4} {'line':>4} {'x0':>5} {'x1':>5} {'y0':>5} {'y1':>5}  {'up/dn/lf/rt':>16} {'w':>4}")
for (m, li, gx0, gx1, ty0, ty1, cl, w) in cands[:18]:
    print(f"{m:4d} {li:4d} {gx0:5d} {gx1:5d} {ty0:5d} {ty1:5d}  "
          f"{str(cl):>16} {w:4d}")
