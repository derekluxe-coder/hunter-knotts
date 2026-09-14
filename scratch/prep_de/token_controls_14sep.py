#!/usr/bin/env python
"""Find and cut a SECOND control card for step 1 that is legible from the ink
alone.

Why this exists (measured this session, see the session report):
  * The 194702_* pool was cut to the token's x-height strip: 49-71 px tall on a
    frame where the ONE control both reader families read correctly (Ibidem,
    ctrl_20260913_175857_01) is 197 px tall.  Seven of its eight cards are
    minim-runs or multi-token; only '_01 Sub' is legible, and a 3-letter
    function word is the class the record already rejected ('ein').
  * A line-level isolation scan found 113 of 117 candidate TextLines are
    vertically interleaved -- but that test is unfair, because a long line can
    interleave with a marginal note at x600 and be perfectly clear at x2500.
    Clearance has to be measured over the TOKEN'S OWN COLUMNS, against real
    foreign INK, not against polygons.

What this does differently:
  1. token boxes from the line's polygon-masked ink column profile (as
     seg_controls_13sep.py);
  2. the token's FULL own-ink vertical extent -- ascenders and descenders
     included -- not the x-height strip;
  3. headroom clamped to half the measured gap to the nearest FOREIGN ink in
     the token's own columns;
  4. ranked by information content (width, vertical structure, zero foreign
     ink), never by which reader might pass it.

Excludes the step-1 target band outright (22.14(8)).  Writes only to
scratch/prep_de/ and scratch/mcp_crops/.  Assigns NO expect string: the eye
pass does that, and only from the ink.
"""
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

STEM = "216_folio97_1777"
FRAME = f"scratch/matricula/{STEM}.jpg"
XML = f"scratch/tk_results/{STEM}.page.xml"
REG = (1840, 1015, 2820, 1260)        # x1,y1,x2,y2 -- step-1 target band
THR = 60
MIN_W, MAX_W = 130, 400               # >=5 letters, not a whole phrase
GAP = 11                              # column gap that separates two tokens
TOP_N = 14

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
        continue                                   # touches the target band

    mine = own_ink[i]
    cols = mine[:, lx0:lx1 + 1].sum(axis=0)
    # segment tokens by runs of inked columns separated by >= GAP blank columns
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
        ty0, ty1 = int(nz[0]), int(nz[-1])         # FULL own-ink extent
        th = ty1 - ty0 + 1

        # x-height band = the rows carrying the densest 50% of this token's ink
        dens = rows[ty0:ty1 + 1]
        cut = np.percentile(dens[dens > 0], 50) if (dens > 0).any() else 0
        core = np.nonzero(dens >= cut)[0]
        xheight = (core[-1] - core[0] + 1) if core.size else th
        structure = th / max(xheight, 1)           # >1.6 => real asc/desc

        # foreign ink in this token's columns, and clearance to it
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

        cands.append(dict(line=i, text=txt, tx0=tx0, ty0=ty0, tw=tw, th=th,
                          above=int(above), below=int(below), fpct=fpct,
                          structure=structure, xheight=int(xheight)))

print(f"{len(cands)} tokens outside the target band, {MIN_W}-{MAX_W} px wide\n")

clean = [c for c in cands if c["fpct"] < 1.0 and c["above"] >= 18 and c["below"] >= 18]
print(f"{len(clean)} have <1% foreign ink AND >=18 px real clearance both ways")

clean.sort(key=lambda c: (-(c["structure"]), -c["tw"]))
print(f"\n{'w':>4} {'h':>4} {'xh':>4} {'struct':>6} {'up':>4} {'dn':>4} {'f%':>5}  "
      f"{'native box':>26}  line text")
for c in clean[:TOP_N]:
    print(f"{c['tw']:4d} {c['th']:4d} {c['xheight']:4d} {c['structure']:6.2f} "
          f"{c['above']:4d} {c['below']:4d} {c['fpct']:5.2f}  "
          f"[{c['tx0']:5d},{c['ty0']:5d},{c['tw']:4d},{c['th']:4d}]  {c['text'][:44]!r}")

# ---- cut the top candidates with clamped headroom ---------------------------
SCALE = 3
sheet = []
for n, c in enumerate(clean[:TOP_N]):
    pad_up = min(c["above"] // 2, 46)
    pad_dn = min(c["below"] // 2, 46)
    x0 = max(0, c["tx0"] - 8)
    y0 = max(0, c["ty0"] - pad_up)
    x1 = min(W, c["tx0"] + c["tw"] + 8)
    y1 = min(H, c["ty0"] + c["th"] + pad_dn)
    crop = img.crop((x0, y0, x1, y1))
    crop = crop.resize((crop.size[0] * SCALE, crop.size[1] * SCALE), Image.LANCZOS)
    path = f"scratch/prep_de/_tokcand_14sep_{n:02d}.jpg"
    crop.save(path, quality=95)
    sheet.append((n, [x0, y0, x1 - x0, y1 - y0], path))
    print(f"cut {n:02d}  native [{x0},{y0},{x1 - x0},{y1 - y0}] "
          f"-> {crop.size[0]}x{crop.size[1]}  {path}")

print("\nEXPECT STRINGS ARE DELIBERATELY UNASSIGNED. The eye assigns them, and "
      "only from the ink -- never from the Transkribus line text printed above.")
