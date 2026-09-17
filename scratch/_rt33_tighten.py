"""Tighten a named candidate to its OWN pen ink and measure the card honestly.

Given a generous box known to contain one handwritten word, this finds the
largest pen-ink cluster inside it, crops to that cluster's extent plus clamped
padding, and reports the edge-ink fractions. It does NOT decide anything: the
numbers exist so the eye has something to disagree with, and on this project
the picture has won that argument four times (22.15(j), 22.20(5), 22.22(5)).
"""
import json
import sys

import cv2
import numpy as np
from PIL import Image

SRC = "scratch/rt33_cap_a.jpg"
OUT = "scratch/_rt33_ink"
PEN = 110

# generous boxes, each eyed first at 3x and known to hold one written word
CANDS = {
    # marital status: a single written word, 7 letters, in the registrar's hand,
    # ~950px above the parentage band, and structurally incapable of answering
    # "who was the father / mother" or "where were they born".
    # widened left to 1080 on the first measurement: at x1=1150 the word's own
    # cluster touched the search box's left edge (left edge-ink 0.122), i.e.
    # the box was clipping the initial letter, not isolating it.
    "widowed": (1080, 1035, 1620, 1165),
    # occupation: same hand, same column, ~800px above the band, likewise
    # incapable of naming a parent or a birthplace.
    "none": (1305, 1715, 1615, 1850),
    # month of birth: a month name cannot answer a parentage question either.
    "april": (700, 1330, 1290, 1460),
}


def main():
    full = Image.open(SRC).convert("L")
    recs = []
    for name, (x1, y1, x2, y2) in CANDS.items():
        g = np.asarray(full.crop((x1, y1, x2, y2)))
        mask = (g < PEN).astype(np.uint8)
        # dilate so a cursive word's broken strokes join into ONE cluster, then
        # take the largest cluster: that is the word, not its neighbours.
        d = cv2.dilate(mask, np.ones((9, 25), np.uint8), iterations=1)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
        if n < 2:
            print(f"{name}: no ink found"); continue
        k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        sel = (lab == k) & (mask > 0)          # the word's own pixels only
        ys, xs = np.nonzero(sel)
        wx1, wx2 = int(xs.min()), int(xs.max()) + 1
        wy1, wy2 = int(ys.min()), int(ys.max()) + 1
        # foreign pen ink inside the generous box but NOT in this word
        foreign = int((mask > 0).sum() - sel.sum())

        pad = 10
        px1, py1 = x1 + wx1 - pad, y1 + wy1 - pad
        px2, py2 = x1 + wx2 + pad, y1 + wy2 + pad
        card = full.crop((px1, py1, px2, py2))
        cm = np.asarray(card) < PEN
        e = 6
        edges = {kk: round(float(v), 4) for kk, v in
                 dict(top=cm[:e, :].mean(), bottom=cm[-e:, :].mean(),
                      left=cm[:, :e].mean(), right=cm[:, -e:].mean()).items()}
        for s in (4, 6):
            card.resize((card.width * s, card.height * s),
                        Image.LANCZOS).save(f"{OUT}/card_{name}_x{s}.png")
        rec = dict(name=name, native_box=[px1, py1, px2, py2],
                   native_size=[px2 - px1, py2 - py1], pad=pad,
                   pen_threshold=PEN, word_pixels=int(sel.sum()),
                   foreign_pen_pixels_in_search_box=foreign,
                   edge_ink_fraction=edges)
        recs.append(rec)
        print(f"{name:9s} native {px2-px1:4d}x{py2-py1:3d} @({px1},{py1})  "
              f"word_px {int(sel.sum()):5d}  foreign_px {foreign:5d}  "
              f"edges t{edges['top']:.3f} b{edges['bottom']:.3f} "
              f"l{edges['left']:.3f} r{edges['right']:.3f}")
    json.dump(recs, open(f"{OUT}/tightened.json", "w"), indent=1)
    print("\nwritten at 4x and 6x. NOTHING IS STAMPED — eye every card.")


if __name__ == "__main__":
    sys.exit(main())
