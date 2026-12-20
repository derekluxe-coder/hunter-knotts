"""Segment the abstract crop into text lines and monospaced character cells.

The source is a TYPEWRITTEN page, so the character pitch is constant. Measuring
the pitch lets any character be addressed by index instead of by eye, which is
what rule 10a asks for: a measured position, not a plausible one.
"""
import numpy as np
from PIL import Image

SRC = "deploy/main/media/130_Henry_Hunter_will_1810_JessamineA304.jpg"
im = Image.open(SRC).convert("L")
a = np.array(im)
print("shape", a.shape)

ink = (a < 160).astype(int)
rows = ink.sum(axis=1)

bands = []
cur = None
for y, v in enumerate(rows):
    if v > 3 and cur is None:
        cur = y
    elif v <= 3 and cur is not None:
        if (y - cur) >= 7:
            bands.append((cur, y))
        cur = None
if cur is not None:
    bands.append((cur, len(rows)))

for i, b in enumerate(bands):
    print("line", i, "y", b, "h", b[1] - b[0], "ink", int(rows[b[0]:b[1]].sum()))

# Column ink profile of the HUNTER block only (skip the partial top lines).
if len(bands) >= 3:
    y0 = bands[2][0]
    y1 = bands[-1][1]
    cols = ink[y0:y1, :].sum(axis=0)
    nz = np.nonzero(cols)[0]
    print("block y", y0, y1, "ink x-range", int(nz.min()), int(nz.max()))

    # Autocorrelation over plausible typewriter pitches.
    sig = cols - cols.mean()
    best = []
    for lag in range(8, 40):
        c = float(np.dot(sig[:-lag], sig[lag:]) / (len(sig) - lag))
        best.append((c, lag))
    best.sort(reverse=True)
    print("top pitch candidates (corr, lag):", [(round(c, 1), l) for c, l in best[:8]])
