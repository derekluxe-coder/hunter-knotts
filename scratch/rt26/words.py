"""Measure word boundaries in a horizontal band by COLUMN INK PROFILE, in native
coordinates -- so a control crop holds exactly one whole word.

Section 20's lesson: "place crop boxes from an ink profile in NATIVE coordinates. An
overview image displayed at 2000 px is shown to you at a further scale factor, and
eyeballing y on the displayed image put every box about 16% out." Section 2's lesson:
"ENGINE CONTROLS ARE SINGLE WORDS ... Crop the one word, pre-scaled x3, and expect
exactly it."

  tools\venv\Scripts\python.exe scratch/rt26/words.py <img> <y0> <y1> [x0] [x1] [gap]

Prints every ink run (candidate word) as  x=<start> w=<width>  plus the row ink
profile of the band, so the vertical extent can be checked too.
"""
import sys

import numpy as np
from PIL import Image


def main():
    src = sys.argv[1]
    y0, y1 = int(sys.argv[2]), int(sys.argv[3])
    x0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    x1 = int(sys.argv[5]) if len(sys.argv) > 5 else None
    gap = int(sys.argv[6]) if len(sys.argv) > 6 else 18

    im = Image.open(src)
    if x1 is None:
        x1 = im.size[0]
    b = im.crop((x0, y0, x1, y1)).convert("L")
    g = np.asarray(b, dtype=np.uint8)

    # rows: where is the ink vertically? (catches a band that bisects a line)
    rowink = (g < 140).mean(axis=1)
    nz = [i for i, v in enumerate(rowink) if v > 0.01]
    print("BAND y=%d..%d  x=%d..%d   ink rows %s..%s of %d  (top gap %s, bottom gap %s)"
          % (y0, y1, x0, x1, nz[0] if nz else None, nz[-1] if nz else None,
             g.shape[0], nz[0] if nz else None,
             (g.shape[0] - 1 - nz[-1]) if nz else None))

    colink = (g < 140).mean(axis=0)
    on = colink > 0.015
    runs, st = [], None
    for i, v in enumerate(on):
        if v and st is None:
            st = i
        elif not v and st is not None:
            runs.append((st, i - 1))
            st = None
    if st is not None:
        runs.append((st, len(on) - 1))

    # merge runs separated by less than `gap` (intra-word pen lifts)
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= gap:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append(list(r))
            merged[-1] = tuple(merged[-1])
    merged = [tuple(m) for m in merged]

    print("%d ink runs (gap>%d px separates words):" % (len(merged), gap))
    for a, b_ in merged:
        if b_ - a < 6:
            continue
        print("   native x=%5d  w=%4d   (x0..x1 = %d..%d)" % (x0 + a, b_ - a + 1, x0 + a, x0 + b_))


if __name__ == "__main__":
    main()
