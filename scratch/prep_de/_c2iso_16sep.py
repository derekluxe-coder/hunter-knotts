"""Isolate ONE complete word from the place column as a control candidate.

The column rule at the left and any numeral at the right are separate ink
runs; this finds the gaps and keeps only the word itself.
"""
import json

import numpy as np
from PIL import Image

IMG = "scratch/matricula/225_folio43_1779.jpg"
# place-column line boxes BELOW the step-2 band (y985). Geometry from PAGE
# XML; no transcript text was opened.
REGIONS = {
    "A": (1473, 1526, 1790, 1650),
    "D": (1490, 2162, 1740, 2290),
}
GAP = 8


def main():
    img = Image.open(IMG).convert("L")
    W, H = img.size
    out = {}
    for tag, (x1, y1, x2, y2) in REGIONS.items():
        reg = np.asarray(img.crop((x1, y1, x2, y2))).astype(float)
        hist, edges = np.histogram(reg, bins=32, range=(0, 255))
        parch = edges[int(np.argmax(hist))]
        ink = reg < (parch * 0.62)
        col = ink.sum(axis=0)
        runs, start, gap = [], None, 0
        for i, v in enumerate(col):
            if v:
                if start is None:
                    start = i
                gap = 0
            elif start is not None:
                gap += 1
                if gap >= GAP:
                    runs.append((start, i - gap))
                    start, gap = None, 0
        if start is not None:
            runs.append((start, len(col) - 1))
        runs = [(a, b) for a, b in runs if b - a >= 40]
        print(f"{tag}: {len(runs)} ink runs wider than 40px -> "
              f"{[(x1 + a, b - a) for a, b in runs]}")
        if not runs:
            continue
        a, b = max(runs, key=lambda r: r[1] - r[0])
        sub = ink[:, a:b + 1]
        rows = np.where(sub.sum(axis=1) != 0)[0]
        wx1, wy1 = x1 + a, y1 + int(rows.min())
        wx2, wy2 = x1 + b + 1, y1 + int(rows.max()) + 1
        best = None
        for pad in range(4, 40, 2):
            bx1, by1 = max(0, wx1 - pad), max(0, wy1 - pad)
            bx2, by2 = min(W, wx2 + pad), min(H, wy2 + pad)
            aa = np.asarray(img.crop((bx1, by1, bx2, by2))).astype(float)
            hh, ee = np.histogram(aa, bins=32, range=(0, 255))
            pp = ee[int(np.argmax(hh))]
            mm = aa < (pp * 0.62)
            tot = int(mm[:3, :].sum() + mm[-3:, :].sum()
                      + mm[:, :3].sum() + mm[:, -3:].sum())
            if tot == 0:
                best = (pad, bx1, by1, bx2, by2)
        if best is None:
            print(f"  {tag}: no clean-edge padding")
            continue
        pad, bx1, by1, bx2, by2 = best
        crop = img.crop((bx1, by1, bx2, by2))
        big = crop.resize((crop.width * 6, crop.height * 6), Image.LANCZOS)
        path = f"scratch/prep_de/_c2iso_{tag}.jpg"
        big.save(path, quality=95)
        out[tag] = {"native": [bx1, by1, bx2 - bx1, by2 - by1], "pad": pad,
                    "word_ink_wh": [wx2 - wx1, wy2 - wy1], "file": path,
                    "rendered": big.size, "edges_clean": True}
        print(f"  {tag} ->", json.dumps(out[tag]))
    with open("scratch/prep_de/_c2iso_16sep.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
