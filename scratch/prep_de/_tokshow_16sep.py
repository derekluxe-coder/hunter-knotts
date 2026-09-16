"""Render candidate cards at fixed padding and report edge-ink numbers.

The eye decides; the numbers are evidence beside it, never instead of it.
"""
import json

import numpy as np
from PIL import Image

IMG = "scratch/matricula/225_folio43_1779.jpg"
WANT = ["L0T11", "L0T694", "L0T482", "L1T656"]
PAD = 16
EDGE = 3


def main():
    toks = {t["id"]: t for t in json.load(open("scratch/prep_de/_tok16sep.json"))}
    img = Image.open(IMG).convert("L")
    W, H = img.size
    for tid in WANT:
        t = toks.get(tid)
        if t is None:
            continue
        x, y, w, h = t["native"]
        bx1, by1 = max(0, x - PAD), max(0, y - PAD)
        bx2, by2 = min(W, x + w + PAD), min(H, y + h + PAD)
        crop = img.crop((bx1, by1, bx2, by2))
        a = np.asarray(crop).astype(float)
        hist, edges = np.histogram(a, bins=32, range=(0, 255))
        parch = edges[int(np.argmax(hist))]
        m = a < (parch * 0.62)
        e = {
            "top": int(m[:EDGE, :].sum()), "bottom": int(m[-EDGE:, :].sum()),
            "left": int(m[:, :EDGE].sum()), "right": int(m[:, -EDGE:].sum()),
        }
        big = crop.resize((crop.width * 6, crop.height * 6), Image.LANCZOS)
        path = f"scratch/prep_de/_c2_{tid}.jpg"
        big.save(path, quality=95)
        print(tid, "native", [bx1, by1, bx2 - bx1, by2 - by1],
              "parchment", int(parch), "edge_ink", json.dumps(e), path)


if __name__ == "__main__":
    main()
