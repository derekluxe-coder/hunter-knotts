"""Search the registrar's column for a control-grade word — by clearance.

Three hand-picked boxes were rejected by eye (widowed: carries the printed form
label "WED", i.e. the expect itself, in the same card; none: the capital was
dropped by the cluster heuristic and all four edge fractions still read 0.000;
april: clipped both sides). The lesson is that edge-ink measures the CROP and
cannot see a fault in the SEGMENTATION, so it certified a mutilated card as
clean. This searches instead for the property a control actually needs:

    a pen-ink word with clear white space on ALL FOUR sides, where "clear"
    counts PRINTED form ink as an intruder too, not just other handwriting.

Ranking is by the smallest of the four clearances. Nothing is stamped; the top
candidates are written at 6x for the eye, which is the gate.
"""
import json
import sys

import cv2
import numpy as np
from PIL import Image

SRC = "scratch/rt33_cap_a.jpg"
OUT = "scratch/_rt33_ink"
PEN = 110          # handwriting: near-black
ANY = 175          # any ink at all, including the faint printed form text
BAND = (470, 2080, 1660, 2610)      # the parentage target band — excluded
# the registrar's column, above the band and below it (informant lines)
ZONES = [("upper", 430, 300, 1700, 2060), ("informant", 610, 2600, 1600, 2830)]
REACH = 70         # how far to look for an intruder before calling it clear


def clearance(any_ink, own, x1, y1, x2, y2):
    """Distance from each side of the box to the nearest ink that is not ours."""
    H, W = any_ink.shape
    foreign = any_ink & ~own
    out = {}
    # up
    d = REACH
    for k in range(1, REACH + 1):
        if y1 - k < 0:
            break
        if foreign[y1 - k, x1:x2].any():
            d = k - 1
            break
    out["top"] = d
    d = REACH
    for k in range(1, REACH + 1):
        if y2 + k >= H:
            break
        if foreign[y2 + k, x1:x2].any():
            d = k - 1
            break
    out["bottom"] = d
    d = REACH
    for k in range(1, REACH + 1):
        if x1 - k < 0:
            break
        if foreign[y1:y2, x1 - k].any():
            d = k - 1
            break
    out["left"] = d
    d = REACH
    for k in range(1, REACH + 1):
        if x2 + k >= W:
            break
        if foreign[y1:y2, x2 + k].any():
            d = k - 1
            break
    out["right"] = d
    return out


def main():
    full = Image.open(SRC).convert("L")
    g = np.asarray(full)
    pen = g < PEN
    any_ink = g < ANY

    recs = []
    for zname, zx1, zy1, zx2, zy2 in ZONES:
        sub = pen[zy1:zy2, zx1:zx2].astype(np.uint8)
        # join letters into words, but not words into lines: wide-but-short kernel
        d = cv2.dilate(sub, np.ones((5, 21), np.uint8), iterations=1)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            if not (120 <= w <= 620 and 38 <= h <= 170):
                continue
            own_sub = (lab == i) & (sub > 0)
            ys, xs = np.nonzero(own_sub)
            if len(xs) < 300:
                continue
            ax1, ax2 = zx1 + int(xs.min()), zx1 + int(xs.max()) + 1
            ay1, ay2 = zy1 + int(ys.min()), zy1 + int(ys.max()) + 1
            if not (ax2 < BAND[0] or ax1 > BAND[2]
                    or ay2 < BAND[1] or ay1 > BAND[3]):
                continue                       # inside the target band
            own_full = np.zeros_like(pen)
            own_full[zy1:zy2, zx1:zx2] = own_sub
            cl = clearance(any_ink, own_full, ax1, ay1, ax2, ay2)
            recs.append(dict(zone=zname, box=[ax1, ay1, ax2, ay2],
                             size=[ax2 - ax1, ay2 - ay1],
                             ink_px=int(own_sub.sum()), clearance=cl,
                             min_clear=min(cl.values())))
    recs.sort(key=lambda r: -r["min_clear"])
    print(f"{'#':>2} {'zone':10s} {'box':>26} {'size':>10} {'ink':>6} "
          f"{'minclr':>6}  clearances (t,b,l,r)")
    for j, r in enumerate(recs[:14]):
        b, c = r["box"], r["clearance"]
        print(f"{j:2d} {r['zone']:10s} ({b[0]:4d},{b[1]:4d},{b[2]:4d},{b[3]:4d}) "
              f"{r['size'][0]:4d}x{r['size'][1]:3d} {r['ink_px']:6d} "
              f"{r['min_clear']:6d}  {c['top']:3d},{c['bottom']:3d},"
              f"{c['left']:3d},{c['right']:3d}")
        pad = max(6, min(14, r["min_clear"] // 2))
        card = full.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
        card.resize((card.width * 6, card.height * 6),
                    Image.LANCZOS).save(f"{OUT}/hit{j:02d}_x6.png")
    json.dump(recs[:14], open(f"{OUT}/search_hits.json", "w"), indent=1)
    print(f"\n{len(recs)} word-shaped candidate(s); top 14 written at 6x. "
          f"NOTHING STAMPED — the eye decides.")


if __name__ == "__main__":
    sys.exit(main())
