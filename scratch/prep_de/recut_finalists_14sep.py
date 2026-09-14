#!/usr/bin/env python
"""Re-cut the shortlisted control candidates at their TRUE bounding boxes.

The contact-sheet pass added 14 px of display padding, which on these dense
pages pulls in a neighbour's descender at the corners even when the token's own
bbox measures 0.00% foreign ink. A control card must contain ONE complete word
and nothing else, so the card is the bbox plus a hair -- 5 px, enough that the
outermost stroke is not shaved, not enough to reach the next line.

Rendered at 5x for the eye. Expects still UNASSIGNED (22.15(a)).
"""
from PIL import Image

MARGIN = 5
SCALE = 5
FINALISTS = [
    ("03160_08_0027", (1680, 701, 176, 91), "f09"),
    ("03160_08_0027", (2234, 892, 156, 48), "f03"),
    ("03160_08_0027", (2083, 168, 191, 63), "f07"),
    ("03160_08_0025", (2410, 1782, 217, 67), "f02"),
    ("03160_08_0025", (335, 1604, 169, 82), "f05"),
    ("03160_08_0025", (386, 1921, 137, 84), "f04"),
]

for stem, (x, y, w, h), tag in FINALISTS:
    img = Image.open(f"scratch/matricula/{stem}.jpg").convert("L")
    W, H = img.size
    box = (max(0, x - MARGIN), max(0, y - MARGIN),
           min(W, x + w + MARGIN), min(H, y + h + MARGIN))
    crop = img.crop(box)
    big = crop.resize((crop.size[0] * SCALE, crop.size[1] * SCALE), Image.LANCZOS)
    out = f"scratch/prep_de/_fin_{stem}_{tag}.jpg"
    big.save(out, quality=96)
    print(f"{stem} {tag}: native [{box[0]},{box[1]},{box[2]-box[0]},"
          f"{box[3]-box[1]}] -> {big.size[0]}x{big.size[1]}  {out}")
