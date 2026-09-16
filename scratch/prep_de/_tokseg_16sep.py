"""Segment candidate CONTROL words from prose lines BELOW the step-2 band.

Geometry only: this script never reads the PAGE XML text or any transcript,
so an expect assigned later comes from ink alone (22.15a). The step-2 target
band is x1460-2860 y560-985; every line used here sits below y985.
"""
import json

import numpy as np
from PIL import Image

IMG = "scratch/matricula/225_folio43_1779.jpg"
LINES = [
    (1793, 1765, 2836, 1859),
    (1825, 2158, 2886, 2258),
    (1806, 2228, 2889, 2328),
    (1790, 1703, 2841, 1800),
]
MIN_W = 90
GAP = 6


def main():
    img = Image.open(IMG).convert("L")
    out = []
    for li, (x1, y1, x2, y2) in enumerate(LINES):
        reg = np.asarray(img.crop((x1, y1, x2, y2))).astype(float)
        ink = reg < (reg.mean() - 0.8 * reg.std())
        col = ink.sum(axis=0)
        toks, run, gap = [], None, 0
        for i, v in enumerate(col):
            if v:
                if run is None:
                    run = i
                gap = 0
            elif run is not None:
                gap += 1
                if gap >= GAP:
                    toks.append((run, i - gap))
                    run, gap = None, 0
        if run is not None:
            toks.append((run, len(col) - 1))
        for a, b in toks:
            w = b - a
            if w < MIN_W:
                continue
            sub = ink[:, a:b + 1]
            rows = np.where(sub.sum(axis=1) != 0)[0]
            if rows.size == 0:
                continue
            out.append({
                "id": f"L{li}T{a}",
                "line": li,
                "native": [x1 + a, y1 + int(rows.min()), w,
                           int(rows.max() - rows.min() + 1)],
            })
    with open("scratch/prep_de/_tok16sep.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("tokens wider than", MIN_W, "px:", len(out))
    for t in out:
        print(" ", t["id"], t["native"])


if __name__ == "__main__":
    main()
