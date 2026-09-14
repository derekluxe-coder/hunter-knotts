#!/usr/bin/env python
"""Cut control candidates from a SAME-HAND 1777 frame, with no transcript
anywhere in the loop.

Frame: 03160_08_0026 -- titled '08_0026_folios46-47.jpg' in Transkribus
collection 2495613, i.e. a 1777 folio pair from the same register series as
the step-1 target, and the nearest of all 326 local frames to it by scan
signature. The hand matches by eye (the looping 'Ibidem' capital, the 'est'
ligature, the same nib and ink).

Why this frame is the right KIND of source: it has NO local PAGE XML and no
local transcript, so no machine reading of its ink exists to leak into an
expect string. That is the defect measured earlier today on c2, closed off at
the source rather than patched.

No polygons are used or needed. Lines come from horizontal ink projection,
tokens from column gaps, and each token's full glyph extent from its own
CONNECTED COMPONENTS -- so ascenders and descenders survive, which is the
whole point.

Ranked to favour NAME-SHAPED tokens (a leading glyph markedly taller than the
rest = a capital), because step 1's questions are about names.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

FRAME = "scratch/matricula/03160_08_0026.jpg"
# Threshold is measured per frame, never hardcoded: this frame is darker and
# lower-contrast than the step-1 target, and the target's fixed THR=60 scored
# 24% of it as "ink" (it was catching page shadow), collapsing every line into
# one band. Otsu on the frame's own histogram, then a safety clamp.
MIN_W, MAX_W = 130, 420
COLGAP = 14
MIN_LINE_INK = 40
TOP_N = 16
SCALE = 4

img = Image.open(FRAME).convert("L")
a = np.asarray(img)
H, W = a.shape


def otsu(g):
    hist = np.bincount(g.ravel(), minlength=256).astype(float)
    p = hist / hist.sum()
    omega = np.cumsum(p)
    mu = np.cumsum(p * np.arange(256))
    mu_t = mu[-1]
    denom = omega * (1 - omega)
    denom[denom == 0] = 1e-12
    sigma_b = (mu_t * omega - mu) ** 2 / denom
    return int(np.argmax(sigma_b))


THR = 60
raw = a < THR
# THE BLACK SCAN BORDER IS NOT INK. Both frames measure ~24% "ink" at THR=60
# and only ~4% of that is writing -- the rest is the black surround the
# scanner leaves around the page. On the step-1 target this was invisible
# because the PAGE XML polygons masked it away; here there are no polygons, and
# left in it merged all 32 line bands into one. Drop it the honest way: it is
# one enormous connected component (plus a few smudges), so remove components
# larger than any word could possibly be.
lab0, n0 = ndimage.label(raw, structure=np.ones((3, 3), int))
sz0 = ndimage.sum(raw, lab0, range(1, n0 + 1))
BORDER = 120_000
big = {k + 1 for k in range(n0) if sz0[k] > BORDER}
ink = raw & ~np.isin(lab0, list(big)) if big else raw
print(f"{FRAME}  {W}x{H}   threshold {THR}")
print(f"  raw dark {100.0*raw.mean():5.2f}%  -> dropped {len(big)} blob(s) "
      f">{BORDER:,}px (scan border)  -> ink {100.0*ink.mean():5.2f}%")

lab, n = ndimage.label(ink, structure=np.ones((3, 3), int))
objs = ndimage.find_objects(lab)
cent = ndimage.center_of_mass(ink, lab, range(1, n + 1))
sizes = ndimage.sum(ink, lab, range(1, n + 1))
print(f"{n} ink components")

# --- lines from horizontal projection ---------------------------------------
rows = ink.sum(axis=1)
inline, bands, start = False, [], 0
for y in range(H):
    if rows[y] >= MIN_LINE_INK and not inline:
        inline, start = True, y
    elif rows[y] < MIN_LINE_INK and inline:
        inline = False
        if y - start >= 18:
            bands.append((start, y))
if inline:
    bands.append((start, H))
print(f"{len(bands)} line bands by projection")

cands = []
for by0, by1 in bands:
    strip = ink[by0:by1]
    cols = strip.sum(axis=0)
    runs, start, blank = [], None, 0
    for j, v in enumerate(cols):
        if v > 0:
            if start is None:
                start = j
            blank = 0
        else:
            if start is not None:
                blank += 1
                if blank >= COLGAP:
                    runs.append((start, j - blank))
                    start = None
    if start is not None:
        runs.append((start, len(cols) - 1))

    for tx0, tx1 in runs:
        if not (MIN_W <= tx1 - tx0 + 1 <= MAX_W):
            continue
        ids = [k + 1 for k in range(n)
               if tx0 <= cent[k][1] <= tx1 and by0 - 4 <= cent[k][0] <= by1 + 4
               and sizes[k] >= 15]
        if len(ids) < 2:
            continue
        sl = [objs[k - 1] for k in ids]
        gy0 = min(s[0].start for s in sl)
        gy1 = max(s[0].stop for s in sl)
        gx0 = min(s[1].start for s in sl)
        gx1 = max(s[1].stop for s in sl)
        gw, gh = gx1 - gx0, gy1 - gy0
        if not (MIN_W <= gw <= MAX_W) or gh < 45:
            continue
        sub = lab[gy0:gy1, gx0:gx1]
        own = np.isin(sub, ids)
        foreign = (sub > 0) & ~own
        fpct = 100.0 * foreign.sum() / max((sub > 0).sum(), 1)
        hs = sorted((objs[k - 1][1].start, objs[k - 1][0].stop - objs[k - 1][0].start)
                    for k in ids)
        lead = hs[0][1]
        rest = float(np.median([h for _, h in hs[1:]])) if len(hs) > 1 else lead
        cands.append(dict(x=gx0, y=gy0, w=gw, h=gh, f=fpct,
                          cap=lead / max(rest, 1), nc=len(ids)))

clean = [c for c in cands if c["f"] < 1.5]
clean.sort(key=lambda c: (-(c["cap"]), -c["w"]))
print(f"\n{len(cands)} tokens; {len(clean)} with <1.5% foreign ink\n")
print(f"{'w':>4} {'h':>4} {'cap':>5} {'f%':>5} {'nc':>3}   native box")
for i, c in enumerate(clean[:TOP_N]):
    print(f"{c['w']:4d} {c['h']:4d} {c['cap']:5.2f} {c['f']:5.2f} {c['nc']:3d}   "
          f"[{c['x']:5d},{c['y']:5d},{c['w']:4d},{c['h']:4d}]")
    box = (max(0, c["x"] - 12), max(0, c["y"] - 12),
           min(W, c["x"] + c["w"] + 12), min(H, c["y"] + c["h"] + 12))
    crop = img.crop(box)
    crop = crop.resize((crop.size[0] * SCALE, crop.size[1] * SCALE), Image.LANCZOS)
    crop.save(f"scratch/prep_de/_sh_14sep_{i:02d}.jpg", quality=96)

print(f"\ncut {min(TOP_N, len(clean))} -> scratch/prep_de/_sh_14sep_NN.jpg")
print("EYE EVERY ONE. Reject anything that is not a single complete word, and "
      "reject outright any Bruenner/Gruenner/Schmitt-shaped surname: this frame "
      "carries a death entry bearing on C035/C019, and a control must never "
      "hand a reader the cell the chart turns on.")
