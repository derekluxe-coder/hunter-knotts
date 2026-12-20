"""Refutation probe: does the reviewer's re-derived threshold rule hold up?"""
import glob
import statistics

import numpy as np
from PIL import Image

print("=" * 78)
print("A) build_deck.py's REAL edge metric (6px band, card-own-median-60)")
print("   applied to the disputed card ctrl_20260917_085000_00.jpg")
print("=" * 78)


def edge_frac(img):
    g = img.convert("L")
    w, h = g.size
    px = list(g.getdata())
    med = statistics.median(px)
    thr = med - 60
    rows = [px[i * w:(i + 1) * w] for i in range(h)]
    band = min(6, h, w)

    def frac(cells):
        cells = list(cells)
        return round(sum(1 for v in cells if v < thr) / len(cells), 6) if cells else None

    return med, thr, {
        "top": frac(v for r in rows[:band] for v in r),
        "bottom": frac(v for r in rows[-band:] for v in r),
        "left": frac(v for r in rows for v in r[:band]),
        "right": frac(v for r in rows for v in r[-band:]),
    }


d = Image.open("scratch/mcp_crops/ctrl_20260917_085000_00.jpg")
med, thr, e = edge_frac(d)
print(f"  card median={med} thr={thr}  edge_ink_fraction={e}")
print(f"  -> all four zero under the project's own crop-median metric? "
      f"{all(v == 0 for v in e.values())}")

print()
print("=" * 78)
print("B) Reviewer's rule (crop median - 60) on the SINGLE outermost pixel line,")
print("   applied to every ctrl_*.jpg card in the pool.")
print("   If this were the record's rule, good cards should pass it.")
print("=" * 78)
fails = 0
tot = 0
for f in sorted(glob.glob("scratch/mcp_crops/ctrl_*.jpg")):
    a = np.asarray(Image.open(f).convert("L")).astype(np.int16)
    m = int(np.median(a))
    t = m - 60
    n = sum(int((x < t).sum()) for x in (a[0, :], a[-1, :], a[:, 0], a[:, -1]))
    tot += 1
    if n > 0:
        fails += 1
    print(f"  {f.split('/')[-1][-30:]:32s} med={m:3d} thr={t:3d}  edge px<thr={n}")
print(f"\n  {fails}/{tot} control cards FAIL the reviewer's re-derived rule.")
