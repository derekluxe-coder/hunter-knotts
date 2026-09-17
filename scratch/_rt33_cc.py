"""RT0033 informant block: connected-component analysis.

Projection profiles failed here (scratch/_rt33_ink.py): the two handwritten
lines share ink, so a horizontal projection sees ONE line 210px tall and any
rectangle drawn on it carries both. That is the same geometry that defeated the
neighbour clamp on the German frames (22.12(2)).

"Cut from ink" therefore has to mean MASKING, not cropping: take the connected
component that is the word, paint every other component white, and the card
carries that word's ink and nothing else — no neighbour imported, no ascender
clipped. This script only MEASURES the components so the eye can decide which
(if any) is a single word.
"""
import sys

import cv2
import numpy as np
from PIL import Image

SRC = "scratch/rt33_cap_a.jpg"
BLOCK = (610, 2600, 1600, 2830)
PEN = 110

full = Image.open(SRC).convert("L")
bx1, by1, bx2, by2 = BLOCK
g = np.asarray(full.crop(BLOCK))
mask = (g < PEN).astype(np.uint8)

n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, connectivity=8)
print(f"block {BLOCK}  {n-1} component(s) at pen<{PEN}\n")
rows = []
for i in range(1, n):
    x, y, w, h, area = stats[i]
    if area < 60:
        continue
    rows.append((area, i, x, y, w, h))
rows.sort(reverse=True)
print(f"{'comp':>5} {'area':>7} {'native box (x1,y1,x2,y2)':>34} {'w':>5} {'h':>4}")
for area, i, x, y, w, h in rows:
    print(f"{i:5d} {area:7d}   ({bx1+x:4d},{by1+y:4d},{bx1+x+w:4d},{by1+y+h:4d})"
          f"   {w:5d} {h:4d}")
print(f"\n{len(rows)} component(s) >= 60px area. A control needs ONE WORD: a "
      f"component whose box is word-shaped and whose ink is one token.")

# paint each big component alone on white, at 4x, for the eye
out = "scratch/_rt33_ink"
for area, i, x, y, w, h in rows[:8]:
    if w < 60 or h < 30:
        continue
    pad = 12
    sub = lab[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad]
    card = np.where(sub == i, 0, 255).astype(np.uint8)
    im = Image.fromarray(card)
    im.resize((im.width * 4, im.height * 4),
              Image.LANCZOS).save(f"{out}/cc{i}_masked_x4.png")
    print(f"  wrote cc{i}_masked_x4.png  ({w}x{h} native, area {area})")
sys.exit(0)
