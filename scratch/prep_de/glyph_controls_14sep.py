#!/usr/bin/env python
"""Third and decisive scan of step 1's control supply -- measuring each token's
TRUE glyph extent instead of its polygon-clipped x-height strip.

THE DEFECT THIS CORRECTS (measured this session):
every control cutter on this frame -- make_control.py, seg_controls_13sep.py,
cut_controls_13sep.py and my own pass 1 -- derives a token's vertical extent
from `ink & TextLine-polygon-mask`.  On 216_folio97_1777 the TextLine polygons
are TIGHT BANDS that cut through ascenders and descenders, so every "token's own
ink extent" so computed is the x-HEIGHT STRIP, not the letters.  Proof:
candidate 02's polygon extent is y1634-1673 (40 px); rendered at that extent the
'l' and 't' ascenders are visibly sliced, and at +18 px they are whole.  Since
cursive Latin in this hand is disambiguated almost entirely by ascenders and
descenders, the cutters have been manufacturing minim-runs and then asking blind
readers to name them.

Here the band comes from BLANK-ROW SEPARATION in the token's own columns, using
ALL ink -- no polygon anywhere in the vertical measurement.  A token is usable
only if its glyph band is separated from its neighbours by real blank rows.
"""
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

STEM = "216_folio97_1777"
FRAME = f"scratch/matricula/{STEM}.jpg"
XML = f"scratch/tk_results/{STEM}.page.xml"
REG = (1840, 1015, 2820, 1260)      # step-1 target band -- excluded, 22.14(8)
THR = 60
MIN_W, MAX_W = 120, 420
GAP = 11                            # blank columns that separate two tokens
MIN_BLANK = 6                       # blank rows that separate two glyph bands
TOP_N = 12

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


def bands(rows, min_blank):
    """Contiguous runs of inked rows, merged across gaps shorter than min_blank."""
    out, start, blank = [], None, 0
    for j, v in enumerate(rows):
        if v >= 2:
            if start is None:
                start = j - blank if blank and out and False else j
            blank = 0
        else:
            if start is not None:
                blank += 1
                if blank >= min_blank:
                    out.append((start, j - blank))
                    start, blank = None, 0
    if start is not None:
        out.append((start, len(rows) - 1))
    return out


cands = []
for i, (pts, txt) in enumerate(lines):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    lx0, ly0, lx1, ly1 = min(xs), min(ys), max(xs), max(ys)
    if not (lx1 < REG[0] or lx0 > REG[2] or ly1 < REG[1] or ly0 > REG[3]):
        continue

    mine = ink & masks[i]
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
        prows = mine[:, tx0:tx1 + 1].sum(axis=1)
        pnz = np.nonzero(prows)[0]
        if pnz.size == 0:
            continue
        py0, py1 = int(pnz[0]), int(pnz[-1])         # polygon-clipped strip

        # --- the true glyph band: ALL ink in these columns, blank-row split ---
        arows = ink[:, tx0:tx1 + 1].sum(axis=1)
        bl = bands(arows, MIN_BLANK)
        mid = (py0 + py1) // 2
        band = next(((b0, b1) for b0, b1 in bl if b0 <= mid <= b1), None)
        if band is None:
            continue
        gy0, gy1 = band
        gh = gy1 - gy0 + 1
        prev = max([b1 for b0, b1 in bl if b1 < gy0], default=-1)
        nxt = min([b0 for b0, b1 in bl if b0 > gy1], default=H)
        cands.append(dict(text=txt, tx0=tx0, tw=tw, gy0=gy0, gh=gh,
                          ph=py1 - py0 + 1, above=gy0 - prev - 1,
                          below=nxt - gy1 - 1,
                          grew=(gy1 - gy0 + 1) - (py1 - py0 + 1)))

print(f"{len(cands)} tokens outside the target band, {MIN_W}-{MAX_W} px wide\n")
clipped = [c for c in cands if c["grew"] >= 8]
print(f"{len(clipped)} of them have a TRUE glyph band at least 8 px taller than "
      f"the polygon strip every cutter used -- i.e. the polygon was cutting "
      f"letters off.")
if cands:
    print(f"median growth: {int(np.median([c['grew'] for c in cands]))} px\n")

# usable = the glyph band stands alone, with real blank rows both sides
good = [c for c in cands if c["above"] >= MIN_BLANK and c["below"] >= MIN_BLANK]
good.sort(key=lambda c: (-min(c["above"], c["below"]), -c["gh"], -c["tw"]))
print(f"{len(good)} tokens whose TRUE glyph band is blank-row separated both "
      f"ways (these are the only honest control candidates on this frame):\n")
print(f"{'w':>4} {'glyphH':>7} {'polyH':>6} {'grew':>5} {'up':>4} {'dn':>4}  "
      f"{'native box':>26}  line text")
for c in good[:TOP_N]:
    print(f"{c['tw']:4d} {c['gh']:7d} {c['ph']:6d} {c['grew']:5d} "
          f"{c['above']:4d} {c['below']:4d}  "
          f"[{c['tx0']:5d},{c['gy0']:5d},{c['tw']:4d},{c['gh']:4d}]  {c['text'][:38]!r}")

SCALE = 4
for n, c in enumerate(good[:TOP_N]):
    pad_up = min(c["above"] // 2, 30)
    pad_dn = min(c["below"] // 2, 30)
    box = (max(0, c["tx0"] - 10), max(0, c["gy0"] - pad_up),
           min(W, c["tx0"] + c["tw"] + 10), min(H, c["gy0"] + c["gh"] + pad_dn))
    crop = img.crop(box)
    crop = crop.resize((crop.size[0] * SCALE, crop.size[1] * SCALE), Image.LANCZOS)
    crop.save(f"scratch/prep_de/_glyph_14sep_{n:02d}.jpg", quality=96)
print(f"\ncut {min(TOP_N, len(good))} cards -> scratch/prep_de/_glyph_14sep_NN.jpg "
      f"(expects UNASSIGNED; the eye assigns them from ink only)")
