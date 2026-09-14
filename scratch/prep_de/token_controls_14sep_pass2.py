#!/usr/bin/env python
"""Second pass over the step-1 frame's control-word supply, with the filter
relaxed so the conclusion is the PAGE'S, not the threshold's.

Pass 1 used foreign ink <1% and >=18 px clearance both ways and returned 7
tokens.  This pass widens to <3% foreign ink and >=10 px clearance, drops the
minimum width to 4 letters, and ranks by vertical structure (ascender/descender
content), which is what actually makes a cursive Latin token identifiable in
isolation.  Tokens already eyed in pass 1 are skipped.
"""
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

STEM = "216_folio97_1777"
FRAME = f"scratch/matricula/{STEM}.jpg"
XML = f"scratch/tk_results/{STEM}.page.xml"
REG = (1840, 1015, 2820, 1260)
THR = 60
MIN_W, MAX_W = 105, 430
GAP = 11
MAX_FOREIGN = 3.0
MIN_CLEAR = 10
TOP_N = 12
ALREADY = {(741, 168), (244, 907), (1166, 1634), (287, 1237),
           (1920, 1967), (248, 1032), (1213, 261)}

img = Image.open(FRAME).convert("L")
a = np.asarray(img)
H, W = a.shape
ink = a < THR

root = ET.parse(XML).getroot()
ns = root.tag.split("}")[0].strip("{")
lines = []
for tl in root.iter("{%s}TextLine" % ns):
    pts = [tuple(map(int, q.split(","))) for q in
           tl.find(".//{%s}Coords" % ns).get("points").split()]
    te = tl.find(".//{%s}TextEquiv/{%s}Unicode" % (ns, ns))
    lines.append((pts, ((te.text or "") if te is not None else "").strip()))

masks = []
for pts, _ in lines:
    m = Image.new("1", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    masks.append(np.asarray(m))
own_ink = [ink & m for m in masks]
all_line_ink = np.zeros_like(ink)
for oi in own_ink:
    all_line_ink |= oi

cands = []
for i, (pts, txt) in enumerate(lines):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    lx0, ly0, lx1, ly1 = min(xs), min(ys), max(xs), max(ys)
    if not (lx1 < REG[0] or lx0 > REG[2] or ly1 < REG[1] or ly0 > REG[3]):
        continue
    mine = own_ink[i]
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
        tw = tx1 - tx0 + 1
        if not (MIN_W <= tw <= MAX_W):
            continue
        rows = mine[:, tx0:tx1 + 1].sum(axis=1)
        nz = np.nonzero(rows)[0]
        if nz.size == 0:
            continue
        ty0, ty1 = int(nz[0]), int(nz[-1])
        th = ty1 - ty0 + 1
        dens = rows[ty0:ty1 + 1]
        cut = np.percentile(dens[dens > 0], 50) if (dens > 0).any() else 0
        core = np.nonzero(dens >= cut)[0]
        xheight = (core[-1] - core[0] + 1) if core.size else th
        structure = th / max(xheight, 1)
        foreign = all_line_ink.copy()
        foreign[:, :tx0] = False
        foreign[:, tx1 + 1:] = False
        foreign &= ~mine
        frows = np.nonzero(foreign.sum(axis=1) >= 2)[0]
        above = ty0 - max([f for f in frows if f < ty0], default=-1)
        below = min([f for f in frows if f > ty1], default=H) - ty1
        inbox = int(foreign[ty0:ty1 + 1].sum())
        tot = int(mine[ty0:ty1 + 1, tx0:tx1 + 1].sum())
        fpct = 100.0 * inbox / max(tot + inbox, 1)
        cands.append(dict(text=txt, tx0=tx0, ty0=ty0, tw=tw, th=th,
                          above=int(above), below=int(below), fpct=fpct,
                          structure=structure, xheight=int(xheight)))

keep = [c for c in cands
        if c["fpct"] < MAX_FOREIGN and c["above"] >= MIN_CLEAR and c["below"] >= MIN_CLEAR
        and (c["tx0"], c["ty0"]) not in ALREADY]
keep.sort(key=lambda c: (-(c["structure"]), -c["tw"]))

print(f"{len(cands)} tokens outside the target band ({MIN_W}-{MAX_W} px wide)")
print(f"{len(keep)} NEW candidates at <{MAX_FOREIGN}% foreign ink "
      f"and >={MIN_CLEAR} px clearance\n")
print(f"{'w':>4} {'h':>4} {'xh':>4} {'struct':>6} {'up':>4} {'dn':>4} {'f%':>5}  "
      f"{'native box':>26}  line text")
for c in keep[:TOP_N]:
    print(f"{c['tw']:4d} {c['th']:4d} {c['xheight']:4d} {c['structure']:6.2f} "
          f"{c['above']:4d} {c['below']:4d} {c['fpct']:5.2f}  "
          f"[{c['tx0']:5d},{c['ty0']:5d},{c['tw']:4d},{c['th']:4d}]  {c['text'][:40]!r}")

SCALE = 3
for n, c in enumerate(keep[:TOP_N]):
    pad_up = min(c["above"] // 2, 46)
    pad_dn = min(c["below"] // 2, 46)
    x0 = max(0, c["tx0"] - 8)
    y0 = max(0, c["ty0"] - pad_up)
    x1 = min(W, c["tx0"] + c["tw"] + 8)
    y1 = min(H, c["ty0"] + c["th"] + pad_dn)
    crop = img.crop((x0, y0, x1, y1))
    crop = crop.resize((crop.size[0] * SCALE, crop.size[1] * SCALE), Image.LANCZOS)
    crop.save(f"scratch/prep_de/_tok2_14sep_{n:02d}.jpg", quality=95)
print(f"\ncut {min(TOP_N, len(keep))} cards to scratch/prep_de/_tok2_14sep_NN.jpg "
      f"-- expects UNASSIGNED, the eye assigns them from ink only")
