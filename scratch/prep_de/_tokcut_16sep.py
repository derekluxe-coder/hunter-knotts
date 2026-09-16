"""Render candidate control cards and MEASURE edge ink honestly.

Edge ink is measured against a threshold derived from the CARD's own
parchment (its bright mode), not from a mean/std that a mostly-blank card
skews - the metric that disagreed with the picture on the first attempt.
"""
import json
import sys

import numpy as np
from PIL import Image

IMG = "scratch/matricula/225_folio43_1779.jpg"
WANT = ["L0T11", "L0T694", "L0T482", "L1T656", "L1T815"]
EDGE = 3


def ink_mask(arr):
    """Ink = clearly darker than this card's own parchment tone."""
    hist, edges = np.histogram(arr, bins=32, range=(0, 255))
    parchment = edges[int(np.argmax(hist))]
    return arr < (parchment * 0.62), parchment


def main():
    toks = {t["id"]: t for t in json.load(open("scratch/prep_de/_tok16sep.json"))}
    img = Image.open(IMG).convert("L")
    W, H = img.size
    report = {}
    for tid in WANT:
        t = toks.get(tid)
        if t is None:
            continue
        x, y, w, h = t["native"]
        best = None
        for pad in range(6, 46, 2):
            bx1, by1 = max(0, x - pad), max(0, y - pad)
            bx2, by2 = min(W, x + w + pad), min(H, y + h + pad)
            a = np.asarray(img.crop((bx1, by1, bx2, by2))).astype(float)
            m, _ = ink_mask(a)
            tot = int(m[:EDGE, :].sum() + m[-EDGE:, :].sum()
                      + m[:, :EDGE].sum() + m[:, -EDGE:].sum())
            if tot == 0:
                best = (pad, bx1, by1, bx2, by2)
        if best is None:
            report[tid] = {"clean_edges": False}
            print(tid, "NO clean-edge padding found")
            continue
        pad, bx1, by1, bx2, by2 = best
        crop = img.crop((bx1, by1, bx2, by2))
        big = crop.resize((crop.width * 6, crop.height * 6), Image.LANCZOS)
        path = f"scratch/prep_de/_c2_{tid}.jpg"
        big.save(path, quality=95)
        a = np.asarray(crop).astype(float)
        m, parch = ink_mask(a)
        report[tid] = {
            "clean_edges": True, "pad": pad,
            "native": [bx1, by1, bx2 - bx1, by2 - by1],
            "ink_px": int(m.sum()),
            "ink_fraction_pct": round(float(m.mean()) * 100, 2),
            "parchment_tone": int(parch), "file": path, "rendered": big.size,
        }
        print(tid, json.dumps(report[tid]))
    with open("scratch/prep_de/_c2_cards_16sep.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    sys.exit(main())
