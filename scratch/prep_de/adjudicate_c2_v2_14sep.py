#!/usr/bin/env python
"""Adjudication v2 -- the v1 measurement was unsound and its answer must not be
used.

v1 binarised at a single threshold (110), which split the word into two ~17k-px
components, then measured holes on ONE of them and reported "0 holes, 6 feet".
That was a measurement of a fragment, not of the word, and it happened to
support my own expect's opponent. Recorded because it is exactly the failure
mode this session has hit twice already: a metric that disagreed with the
picture, where the picture was right.

v2 unions every substantial component into one word body and sweeps the
threshold, so the conclusion cannot ride on one arbitrary cut.

THE QUESTION: does the word end in a CLOSED round letter ('...co', my expect
'Dominico') or in an open terminal flourish (cowork-opus's blind reading,
'Domini')? A closed letter encloses background = a hole in the rightmost
quarter of the word.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

CARD = "scratch/mcp_crops/ctrl_20260914_194511_00.jpg"
a = np.asarray(Image.open(CARD).convert("L"))
H, W = a.shape
print(f"card {W}x{H}\n")
print(f"{'thr':>4} {'body px':>8} {'x-span':>12} {'holes>=20px (x-centre, size)'}")

for thr in (90, 110, 130, 150, 170):
    ink = a < thr
    lab, n = ndimage.label(ink, structure=np.ones((3, 3), int))
    if n == 0:
        continue
    sz = ndimage.sum(ink, lab, range(1, n + 1))
    keep = [i + 1 for i in range(n) if sz[i] >= 400]
    body = np.isin(lab, keep)
    if not body.any():
        continue
    ys, xs = np.nonzero(body)
    bx0, bx1 = xs.min(), xs.max()
    # close small stroke breaks so an 'o' drawn with a hairline gap still reads
    # as closed -- without this, cursive loops leak and every hole vanishes
    closed = ndimage.binary_closing(body, structure=np.ones((5, 5), bool))
    filled = ndimage.binary_fill_holes(closed)
    holes = filled & ~closed
    hl, hn = ndimage.label(holes, structure=np.ones((3, 3), int))
    hsz = ndimage.sum(holes, hl, range(1, hn + 1)) if hn else []
    found = []
    for i in range(hn):
        if hsz[i] < 20:
            continue
        hy, hx = np.nonzero(hl == (i + 1))
        pos = (hx.mean() - bx0) / max(bx1 - bx0, 1)
        found.append((pos, int(hsz[i])))
    found.sort()
    desc = "  ".join(f"{p*100:.0f}%:{s}" for p, s in found) or "(none)"
    print(f"{thr:>4} {body.sum():>8} {bx0:>5}-{bx1:<6} {desc}")

print("\nreading the position column: a hole at ~0-15% across the word is the "
      "capital D's bowl; one at ~20-30% is the second letter 'o'; ONE PAST "
      "~80% IS A FINAL CLOSED LETTER, which 'Domini' does not have.")
