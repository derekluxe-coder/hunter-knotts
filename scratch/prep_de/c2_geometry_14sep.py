#!/usr/bin/env python
"""Measure whether step 1's control card c2 (ctrl_20260913_194702_03, expect
'parocho') is vertically clipped by the ink-segmenting cutter.

The question this answers: is opus's repeated refusal of c2 a READER fault or a
CARD fault?  22.14(1) measured foreign ink (1.2%) and concluded "not a card
defect" -- but foreign ink measures CONTAMINATION, not LEGIBILITY.  A cut that
keeps only the x-height band is 0% contaminated and still unreadable, because
cursive Latin is disambiguated by ascenders and descenders.

Outputs (all under scratch/prep_de/, nothing under record/):
  _c2_context_14sep.jpg   the same native box with generous margin, scale 3
  _c2_rowprofile_14sep.txt the ink row profile over the word's own columns
"""
import json
import os
import xml.etree.ElementTree as ET

from PIL import Image

FRAME = "scratch/matricula/216_folio97_1777.jpg"
XML = "scratch/tk_results/216_folio97_1777.page.xml"
CARD_NATIVE = [736, 163, 201, 66]          # x, y, w, h  (from the manifest)
C1_NATIVE = [246, 943, 199, 197]           # Ibidem, the control both families pass
MARGIN = 130
SCALE = 3

x, y, w, h = CARD_NATIVE
img = Image.open(FRAME)
print(f"frame            : {img.size[0]}x{img.size[1]}")
print(f"c2 native box    : {CARD_NATIVE}  -> {w}x{h}")
print(f"c1 native box    : {C1_NATIVE}  -> {C1_NATIVE[2]}x{C1_NATIVE[3]}")
print(f"c2 height / c1 height = {h / C1_NATIVE[3]:.2f}")

# ---- 1. what does PAGE XML say the containing TextLine's extent is? ----------
ns = {"p": "http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15"}
try:
    root = ET.parse(XML).getroot()
except Exception as exc:                                    # pragma: no cover
    root = None
    print(f"PAGE XML unreadable: {exc}")

if root is not None:
    hits = []
    for tl in root.iter():
        if not tl.tag.endswith("TextLine"):
            continue
        coords = next((c for c in tl if c.tag.endswith("Coords")), None)
        if coords is None:
            continue
        pts = [tuple(int(v) for v in pt.split(","))
               for pt in coords.get("points", "").split()]
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
        # horizontal overlap with the card, any vertical relationship
        if bx1 >= x and bx0 <= x + w and by1 >= y - MARGIN and by0 <= y + h + MARGIN:
            txt = ""
            for te in tl.iter():
                if te.tag.endswith("Unicode") and te.text:
                    txt = te.text
            hits.append((by0, by1, bx0, bx1, txt))
    print("\nTextLines sharing the card's columns (y-1 .. y+h+margin):")
    for by0, by1, bx0, bx1, txt in sorted(hits):
        inside = "CARD" if (by0 >= y - 2 and by1 <= y + h + 2) else "    "
        print(f"  {inside} y{by0:5d}-{by1:5d} (h={by1 - by0:4d})  x{bx0:5d}-{bx1:5d}  {txt[:70]!r}")

# ---- 2. ink row profile over the word's own columns, in a tall window -------
win_top = max(0, y - MARGIN)
win_bot = min(img.size[1], y + h + MARGIN)
g = img.convert("L").crop((x, win_top, x + w, win_bot))
px = g.load()
gw, gh = g.size
# Otsu-free: ink = pixels darker than (mean - 1 stdev) of the window
vals = [px[i, j] for j in range(gh) for i in range(gw)]
mean = sum(vals) / len(vals)
var = sum((v - mean) ** 2 for v in vals) / len(vals)
thr = mean - (var ** 0.5)
rows = []
for j in range(gh):
    n = sum(1 for i in range(gw) if px[i, j] < thr)
    rows.append(n)

lines = [f"window y{win_top}..{win_bot} over card columns x{x}..{x + w}",
         f"ink threshold {thr:.1f} (mean {mean:.1f})",
         "abs_y  rel_to_card  ink_px  bar"]
for j, n in enumerate(rows):
    ay = win_top + j
    rel = "INSIDE " if y <= ay < y + h else ("above  " if ay < y else "below  ")
    lines.append(f"{ay:5d}  {rel}  {n:4d}  {'#' * min(n, 60)}")
open("scratch/prep_de/_c2_rowprofile_14sep.txt", "w", encoding="utf-8").write("\n".join(lines))

ink_rows = [win_top + j for j, n in enumerate(rows) if n >= 3]
inside = [a for a in ink_rows if y <= a < y + h]
above = [a for a in ink_rows if a < y]
below = [a for a in ink_rows if a >= y + h]


def runs(seq):
    out, start, prev = [], None, None
    for a in seq:
        if start is None:
            start = prev = a
            continue
        if a == prev + 1:
            prev = a
        else:
            out.append((start, prev))
            start = prev = a
    if start is not None:
        out.append((start, prev))
    return out


print(f"\nink rows (>=3 dark px) in the window, as contiguous bands:")
for a, b in runs(ink_rows):
    tag = "INSIDE CARD" if (a >= y and b < y + h) else "outside/straddling"
    print(f"  y{a:5d}-{b:5d}  h={b - a + 1:4d}  {tag}")
print(f"\ncard covers y{y}..{y + h - 1}")
print(f"ink rows above the card top   : {len(above)}")
print(f"ink rows below the card bottom: {len(below)}")

# ---- 3. render the context crop ---------------------------------------------
cx0 = max(0, x - MARGIN)
cy0 = max(0, y - MARGIN)
cx1 = min(img.size[0], x + w + MARGIN)
cy1 = min(img.size[1], y + h + MARGIN)
ctx = img.crop((cx0, cy0, cx1, cy1))
ctx = ctx.resize((ctx.size[0] * SCALE, ctx.size[1] * SCALE), Image.LANCZOS)
ctx.save("scratch/prep_de/_c2_context_14sep.jpg", quality=95)
print(f"\ncontext crop  : native [{cx0},{cy0},{cx1 - cx0},{cy1 - cy0}] "
      f"-> {ctx.size[0]}x{ctx.size[1]}  scratch/prep_de/_c2_context_14sep.jpg")
print("card box inside that crop, at scale 3: "
      f"[{(x - cx0) * SCALE},{(y - cy0) * SCALE},{w * SCALE},{h * SCALE}]")
