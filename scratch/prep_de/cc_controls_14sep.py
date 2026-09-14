#!/usr/bin/env python
"""Cut control candidates by CONNECTED-COMPONENT extent -- the correct fix for
the defect measured earlier this session.

THE DEFECT: every cutter so far took a token's vertical extent from
`ink & TextLine-polygon-mask`. On this frame the polygons are tight bands that
slice ascenders and descenders, so the cards came out as x-height strips --
minim runs that no honest reader can name. My own first two rescue attempts
were no better: padding the strip just adds blank paper, and splitting on
blank rows over-merges on a dense page (bands of 739 and 2411 px, i.e. whole
stacks of lines).

THE FIX: in cursive, a letter and its ascender are ONE CONNECTED STROKE. So
label the page's ink components and select the components that BELONG to the
token -- centroid inside the token's own column range and inside its line's
band -- then take their union. Ascenders and descenders come along because
they are part of the same component; the neighbouring line does not, because
its components' centroids sit elsewhere.

Also scores each token for being NAME-SHAPED from the ink alone (a leading
glyph markedly taller than the rest = a capital), because step 1's questions
are about names and a control should exercise that skill. No transcript is
consulted for selection or for the expect.
"""
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

STEM = "216_folio97_1777"
FRAME = f"scratch/matricula/{STEM}.jpg"
XML = f"scratch/tk_results/{STEM}.page.xml"
REG = (1840, 1015, 2820, 1260)         # step-1 target band -- excluded, 22.14(8)
THR = 60
MIN_W, MAX_W = 120, 420
GAP = 11
TOP_N = 14

img = Image.open(FRAME).convert("L")
a = np.asarray(img)
H, W = a.shape
ink = a < THR

lab, n = ndimage.label(ink, structure=np.ones((3, 3), int))
print(f"{n} ink components on the frame")
objs = ndimage.find_objects(lab)
cent = ndimage.center_of_mass(ink, lab, range(1, n + 1))
sizes = ndimage.sum(ink, lab, range(1, n + 1))

root = ET.parse(XML).getroot()
ns = root.tag.split("}")[0].strip("{")
lines = []
for tl in root.iter("{%s}TextLine" % ns):
    pts = [tuple(map(int, q.split(","))) for q in
           tl.find(".//{%s}Coords" % ns).get("points").split()]
    lines.append(pts)

cands = []
for pts in lines:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    lx0, ly0, lx1, ly1 = min(xs), min(ys), max(xs), max(ys)
    if not (lx1 < REG[0] or lx0 > REG[2] or ly1 < REG[1] or ly0 > REG[3]):
        continue
    m = Image.new("1", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    mine = ink & np.asarray(m)
    cols = mine[:, lx0:lx1 + 1].sum(axis=0)
    runs, start, blank = [], None, 0
    for j, v in enumerate(cols):
        if v > 0:
            if start is None:
                start = j
            blank = 0
        else:
            if start is not None:
                blank += 1
                if blank >= GAP:
                    runs.append((start, j - blank))
                    start = None
    if start is not None:
        runs.append((start, len(cols) - 1))

    for r0, r1 in runs:
        tx0, tx1 = lx0 + r0, lx0 + r1
        if not (MIN_W <= tx1 - tx0 + 1 <= MAX_W):
            continue
        prows = np.nonzero(mine[:, tx0:tx1 + 1].sum(axis=1))[0]
        if prows.size == 0:
            continue
        py0, py1 = int(prows[0]), int(prows[-1])

        # components whose CENTROID belongs to this token
        ids = []
        for k in range(n):
            cy, cx = cent[k]
            if tx0 <= cx <= tx1 and py0 - 4 <= cy <= py1 + 4 and sizes[k] >= 12:
                ids.append(k + 1)
        if not ids:
            continue
        sl = [objs[k - 1] for k in ids]
        by0 = min(s[0].start for s in sl)
        by1 = max(s[0].stop for s in sl)
        bx0 = min(s[1].start for s in sl)
        bx1 = max(s[1].stop for s in sl)
        bw, bh = bx1 - bx0, by1 - by0
        if not (MIN_W <= bw <= MAX_W) or bh < 20:
            continue

        sub = lab[by0:by1, bx0:bx1]
        own = np.isin(sub, ids)
        other = (sub > 0) & ~own
        fpct = 100.0 * other.sum() / max((sub > 0).sum(), 1)

        # name-shaped from ink: leading glyph much taller than the rest
        hs = sorted(((objs[k - 1][1].start, objs[k - 1][0].stop - objs[k - 1][0].start)
                     for k in ids))
        lead = hs[0][1] if hs else 0
        rest = np.median([h for _, h in hs[1:]]) if len(hs) > 1 else lead
        capital = lead / max(rest, 1)
        xh = np.median([h for _, h in hs]) if hs else bh
        cands.append(dict(bx0=bx0, by0=by0, bw=bw, bh=bh, fpct=fpct,
                          capital=capital, struct=bh / max(xh, 1),
                          ncomp=len(ids), pstrip=py1 - py0 + 1))

print(f"{len(cands)} tokens outside the target band\n")
clean = [c for c in cands if c["fpct"] < 2.0 and c["bh"] >= 55]
clean.sort(key=lambda c: (-(c["capital"]), -(c["struct"]), -c["bw"]))
print(f"{len(clean)} with <2% foreign ink and a glyph box >=55 px tall")
print(f"\n{'w':>4} {'h':>4} {'strip':>5} {'grew':>5} {'cap':>5} {'struct':>6} "
      f"{'f%':>5} {'nc':>3}  {'native box':>26}")
for c in clean[:TOP_N]:
    print(f"{c['bw']:4d} {c['bh']:4d} {c['pstrip']:5d} {c['bh'] - c['pstrip']:5d} "
          f"{c['capital']:5.2f} {c['struct']:6.2f} {c['fpct']:5.2f} {c['ncomp']:3d}  "
          f"[{c['bx0']:5d},{c['by0']:5d},{c['bw']:4d},{c['bh']:4d}]")

SCALE = 4
for i, c in enumerate(clean[:TOP_N]):
    box = (max(0, c["bx0"] - 12), max(0, c["by0"] - 12),
           min(W, c["bx0"] + c["bw"] + 12), min(H, c["by0"] + c["bh"] + 12))
    crop = img.crop(box)
    crop = crop.resize((crop.size[0] * SCALE, crop.size[1] * SCALE), Image.LANCZOS)
    crop.save(f"scratch/prep_de/_cc_14sep_{i:02d}.jpg", quality=96)
print(f"\ncut {min(TOP_N, len(clean))} -> scratch/prep_de/_cc_14sep_NN.jpg "
      f"(expects UNASSIGNED; the eye assigns them from ink only)")
