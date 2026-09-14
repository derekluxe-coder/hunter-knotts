#!/usr/bin/env python
"""Verify the chosen control card honestly before it is allowed near a reader.

WHY THE RE-MEASURE: the contact-sheet metric called the 'Humpp' box 0.00%
foreign ink while the render plainly showed a neighbour's stroke inside it.
The bug was mine -- "own" components were selected by CENTROID INSIDE THE BOX,
so any intruding stroke whose centroid happened to land in the box was counted
as part of the token. Here "own" is the token's own horizontal-dilation BLOB,
which is what defined the token in the first place; everything else in the box
is foreign, by construction.

Card: 03160_08_0027 [2234,892,156,48] -- read by eye from the ink as a
capitalised eight-letter Latin given name. No transcript exists for this frame
locally, so the expect cannot have come from a machine (22.15(a)).
"""
import numpy as np
from PIL import Image
from scipy import ndimage

STEM = "03160_08_0027"
BOX = (2234, 892, 156, 48)
MARGIN = 5
THR = 60
BORDER = 120_000
DILATE = 13

img = Image.open(f"scratch/matricula/{STEM}.jpg").convert("L")
a = np.asarray(img)
H, W = a.shape
raw = a < THR
lab0, n0 = ndimage.label(raw, structure=np.ones((3, 3), int))
sz = ndimage.sum(raw, lab0, range(1, n0 + 1))
big = [k + 1 for k in range(n0) if sz[k] > BORDER]
ink = raw & ~np.isin(lab0, big) if big else raw

wide = ndimage.binary_dilation(ink, structure=np.ones((1, DILATE), bool))
blobs, nb = ndimage.label(wide, structure=np.ones((3, 3), int))

x, y, w, h = BOX
cx, cy = x + w // 2, y + h // 2
# the blob that owns the token: most common blob label over the token's ink
region = blobs[y:y + h, x:x + w][ink[y:y + h, x:x + w]]
vals, counts = np.unique(region[region > 0], return_counts=True)
mine = int(vals[np.argmax(counts)])
print(f"token blob id {mine}  ({counts.max()} of {region.size} inked px in box)")

bx0, by0 = max(0, x - MARGIN), max(0, y - MARGIN)
bx1, by1 = min(W, x + w + MARGIN), min(H, y + h + MARGIN)
sub_ink = ink[by0:by1, bx0:bx1]
sub_blob = blobs[by0:by1, bx0:bx1]
own = sub_ink & (sub_blob == mine)
foreign = sub_ink & (sub_blob != mine)
pct = 100.0 * foreign.sum() / max(sub_ink.sum(), 1)
print(f"card box [{bx0},{by0},{bx1-bx0},{by1-by0}]")
print(f"  own ink     {own.sum():6d} px")
print(f"  FOREIGN ink {foreign.sum():6d} px  = {pct:5.2f}% of ink in the card")

if foreign.sum():
    fl, fn = ndimage.label(foreign, structure=np.ones((3, 3), int))
    fsz = ndimage.sum(foreign, fl, range(1, fn + 1))
    print(f"  foreign fragments: {fn}, largest {int(fsz.max())} px")
    print("  (a few specks are page noise; a stroke of hundreds of px is a "
          "neighbouring letter and VOIDS the card)")

# does the token's own ink touch the card edge? (= the word is being clipped)
edge = (own[0, :].sum(), own[-1, :].sum(), own[:, 0].sum(), own[:, -1].sum())
print(f"  own ink on card edges top/bottom/left/right: {edge}")
print("  all zero = the whole word is inside the card, nothing shaved")

# how much of the token is ascender/descender (the thing the old cutters lost)
rows = own.sum(axis=1)
nz = np.nonzero(rows)[0]
core = np.nonzero(rows >= np.percentile(rows[rows > 0], 50))[0]
print(f"  glyph height {nz[-1]-nz[0]+1} px, x-height band {core[-1]-core[0]+1} px "
      f"-> ascender/descender content {100*(1-(core[-1]-core[0]+1)/(nz[-1]-nz[0]+1)):.0f}%")

for scale, tag in ((3, ""), (6, "_x6")):
    crop = img.crop((bx0, by0, bx1, by1))
    crop = crop.resize((crop.size[0] * scale, crop.size[1] * scale), Image.LANCZOS)
    out = f"scratch/prep_de/_card_final_14sep{tag}.jpg"
    crop.save(out, quality=96)
    print(f"  rendered {crop.size[0]}x{crop.size[1]} -> {out}")
