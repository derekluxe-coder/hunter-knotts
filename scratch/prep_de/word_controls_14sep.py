#!/usr/bin/env python
"""Cut control candidates from the same-hand 1777 frames, with NO transcript
and NO PAGE XML anywhere in the loop.

Every earlier approach failed on a different rock, all recorded today:
  * polygon-masked extents  -> x-height strips, ascenders sliced off;
  * blank-row band splitting -> over-merges on a dense page (739, 2411 px);
  * horizontal line projection -> merges all lines into a handful of bands.
This one never asks "where are the lines". A WORD is a run of letters close
together horizontally, so dilate the ink horizontally until a word's letters
touch, label, and take each blob as a token. The card is then the blob's own
UNDILATED ink -- so ascenders and descenders come along, because in cursive
they are part of the same stroke.

The scan border is dropped first: these frames read ~24% "ink" at THR=60 and
only ~4-7% is writing; the rest is the scanner surround, which is one huge
connected component. Leaving it in is what collapsed the projection.

Expect strings are NOT assigned here. The eye assigns them from the ink, per
Derek's standing rule (NEXT_SESSION 22.15(a)).
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

FRAMES = ["scratch/matricula/03160_08_0025.jpg",
          "scratch/matricula/03160_08_0027.jpg"]
THR = 60
BORDER = 120_000
DILATE = int(sys.argv[1]) if len(sys.argv) > 1 else 13
MIN_W, MAX_W = 135, 400
MIN_H = 48
TOP_N = 10
SCALE = 4


def load(path):
    img = Image.open(path).convert("L")
    a = np.asarray(img)
    raw = a < THR
    lab0, n0 = ndimage.label(raw, structure=np.ones((3, 3), int))
    sz = ndimage.sum(raw, lab0, range(1, n0 + 1))
    big = [k + 1 for k in range(n0) if sz[k] > BORDER]
    ink = raw & ~np.isin(lab0, big) if big else raw
    return img, ink, len(big), raw.mean(), ink.mean()


for path in FRAMES:
    img, ink, nbig, rawfrac, inkfrac = load(path)
    H, W = ink.shape
    print(f"\n=== {path}  {W}x{H}")
    print(f"    raw dark {100*rawfrac:5.2f}%  -dropped {nbig} border blob(s)-> "
          f"ink {100*inkfrac:5.2f}%")

    # letters -> words by horizontal dilation only
    wide = ndimage.binary_dilation(ink, structure=np.ones((1, DILATE), bool))
    blobs, nb = ndimage.label(wide, structure=np.ones((3, 3), int))
    print(f"    dilate {DILATE}px -> {nb} word blobs")

    comps, nc = ndimage.label(ink, structure=np.ones((3, 3), int))
    cobj = ndimage.find_objects(comps)
    ccent = ndimage.center_of_mass(ink, comps, range(1, nc + 1))
    csz = ndimage.sum(ink, comps, range(1, nc + 1))

    rows = []
    for sl in ndimage.find_objects(blobs):
        if sl is None:
            continue
        y0, y1 = sl[0].start, sl[0].stop
        x0, x1 = sl[1].start, sl[1].stop
        sub = ink[y0:y1, x0:x1]
        ys, xs = np.nonzero(sub)
        if ys.size == 0:
            continue
        gy0, gy1 = y0 + ys.min(), y0 + ys.max() + 1
        gx0, gx1 = x0 + xs.min(), x0 + xs.max() + 1
        w, h = gx1 - gx0, gy1 - gy0
        if not (MIN_W <= w <= MAX_W) or h < MIN_H:
            continue
        ids = [k + 1 for k in range(nc)
               if gx0 <= ccent[k][1] < gx1 and gy0 <= ccent[k][0] < gy1
               and csz[k] >= 15]
        if len(ids) < 2:
            continue
        box = comps[gy0:gy1, gx0:gx1]
        own = np.isin(box, ids)
        foreign = (box > 0) & ~own
        f = 100.0 * foreign.sum() / max((box > 0).sum(), 1)
        hs = sorted((cobj[k-1][1].start, cobj[k-1][0].stop - cobj[k-1][0].start)
                    for k in ids)
        lead = hs[0][1]
        rest = float(np.median([q for _, q in hs[1:]])) if len(hs) > 1 else lead
        rows.append(dict(x=gx0, y=gy0, w=w, h=h, f=f, cap=lead/max(rest, 1),
                         nc=len(ids)))

    clean = [r for r in rows if r["f"] < 1.0]
    clean.sort(key=lambda r: (-(r["cap"]), -r["w"]))
    print(f"    {len(rows)} tokens in range; {len(clean)} with <1% foreign ink")
    print(f"    {'w':>4} {'h':>4} {'cap':>5} {'f%':>5} {'nc':>3}   native box")
    stem = path.split("/")[-1].replace(".jpg", "")
    for i, r in enumerate(clean[:TOP_N]):
        print(f"    {r['w']:4d} {r['h']:4d} {r['cap']:5.2f} {r['f']:5.2f} "
              f"{r['nc']:3d}   [{r['x']:5d},{r['y']:5d},{r['w']:4d},{r['h']:4d}]")
        bx = (max(0, r["x"]-14), max(0, r["y"]-14),
              min(W, r["x"]+r["w"]+14), min(H, r["y"]+r["h"]+14))
        crop = img.crop(bx)
        crop = crop.resize((crop.size[0]*SCALE, crop.size[1]*SCALE), Image.LANCZOS)
        crop.save(f"scratch/prep_de/_wc_{stem}_{i:02d}.jpg", quality=96)

print("\nEYE EVERY CARD. Reject: anything that is not ONE complete word; any "
      "word whose reading you can only reach by guessing; and outright any "
      "Bruenner/Gruenner/Schmitt-shaped surname -- this series carries a death "
      "entry bearing on C019/C035 and a control must never hand a reader the "
      "cell the chart turns on.")
