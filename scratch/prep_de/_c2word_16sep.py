"""Cut the place-column word ALONE (no numeral, no neighbouring line) at 10x.

Finds the vertical gap that separates the word from the numeral to its right
and the horizontal gap that separates it from the line below, then reports
what is actually inside the card so the eye can name it stroke by stroke.
"""
import json

import numpy as np
from PIL import Image

IMG = "scratch/matricula/225_folio43_1779.jpg"
# the word's own ink run, from _c2iso_16sep.py: x1503 width 274, line y1526-1650
X1, X2 = 1500, 1800
Y1, Y2 = 1520, 1660


def main():
    img = Image.open(IMG).convert("L")
    reg = np.asarray(img.crop((X1, Y1, X2, Y2))).astype(float)
    hist, edges = np.histogram(reg, bins=32, range=(0, 255))
    parch = edges[int(np.argmax(hist))]
    ink = reg < (parch * 0.62)
    col = ink.sum(axis=0)
    print("column ink profile (native x -> px):")
    runs, start, gap = [], None, 0
    for i, v in enumerate(col):
        if v:
            if start is None:
                start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= 4:
                runs.append((start, i - gap))
                start, gap = None, 0
    if start is not None:
        runs.append((start, len(col) - 1))
    for a, b in runs:
        print(f"   run x{X1 + a}-{X1 + b}  width {b - a}")
    if not runs:
        return
    a, b = max(runs, key=lambda r: r[1] - r[0])
    sub = ink[:, a:b + 1]
    rowsum = sub.sum(axis=1)
    rows = np.where(rowsum != 0)[0]
    print(f"word run x{X1 + a}-{X1 + b}, rows y{Y1 + int(rows.min())}"
          f"-{Y1 + int(rows.max())}")
    wx1, wx2 = X1 + a - 10, X1 + b + 10
    wy1, wy2 = Y1 + int(rows.min()) - 12, Y1 + int(rows.max()) + 12
    crop = img.crop((wx1, wy1, wx2, wy2))
    big = crop.resize((crop.width * 10, crop.height * 10), Image.LANCZOS)
    big.save("scratch/prep_de/_c2word_10x.jpg", quality=96)
    print("card native", [wx1, wy1, wx2 - wx1, wy2 - wy1],
          "rendered", big.size)
    json.dump({"native": [wx1, wy1, wx2 - wx1, wy2 - wy1]},
              open("scratch/prep_de/_c2word_16sep.json", "w"), indent=1)


if __name__ == "__main__":
    main()
