"""Re-aim the step 3 and step 4 bands onto the HALF-PAGE frames actually on disk.

Both regions were written for a FULL two-page frame and then pointed at a
half-page crop, so both overrun the right edge by a wide margin:
  step 3  region x1200..3000 on a frame 1737 px wide  (1263 px past the edge)
  step 4  region x 300..2700 on a frame 1772 px wide  ( 928 px past the edge)
A region that runs off the image does not fail loudly - it silently renders a
narrower crop than the run sheet claims, which is the same class of defect as
22.13(2) (a band that did not cover its entry) and 22.14(8) (a band clipped on
both axes). Aim it from the page, verify by render.

The band is set from INK GEOMETRY - the written block's own extent - not by
reading the page. That keeps the orchestrator's eye on the rectangle rather
than on the answers (the step-1 contamination note, 22.21).
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

FRAMES = {
    "step3": "scratch/matricula/03168_03_0009R.jpg",
    "step4": "scratch/matricula/03168_03_0019L.jpg",
}
OUT = "scratch/_reaim"


def block(path):
    im = Image.open(path).convert("L")
    g = np.asarray(im).astype(np.int16)
    H, W = g.shape
    # 1. the parchment: these scans sit on a BLACK surround that is darker than
    #    any ink, so a naive global threshold selects the surround, not the
    #    writing. Find the light page first.
    bright = g > 140
    cols = bright.sum(axis=0)
    rows = bright.sum(axis=1)
    cx = np.nonzero(cols > H * 0.25)[0]
    ry = np.nonzero(rows > W * 0.25)[0]
    px1, px2 = int(cx.min()), int(cx.max()) + 1
    py1, py2 = int(ry.min()), int(ry.max()) + 1
    page = g[py1:py2, px1:px2]
    # 2. ink = clearly darker than this page's own parchment level
    level = int(np.median(page))
    thr = max(60, level - 55)
    ink = page < thr
    # 3. the written block: columns/rows carrying real ink density
    c = ink.sum(axis=0)
    r = ink.sum(axis=1)
    cn = np.nonzero(c > max(3, c.max() * 0.06))[0]
    rn = np.nonzero(r > max(3, r.max() * 0.06))[0]
    return dict(size=(W, H), page_box=[px1, py1, px2, py2], parchment=level,
                ink_threshold=thr,
                block=[px1 + int(cn.min()), py1 + int(rn.min()),
                       px1 + int(cn.max()) + 1, py1 + int(rn.max()) + 1])


def main():
    import os
    os.makedirs(OUT, exist_ok=True)
    res = {}
    for name, path in FRAMES.items():
        b = block(path)
        W, H = b["size"]
        x1, y1, x2, y2 = b["block"]
        M = 12                                   # a little air around the block
        x1, y1 = max(0, x1 - M), max(0, y1 - M)
        x2, y2 = min(W, x2 + M), min(H, y2 + M)
        region = [x1, y1, x2 - x1, y2 - y1]
        fits = (x1 >= 0 and y1 >= 0 and x2 <= W and y2 <= H)
        res[name] = dict(frame=path, size=[W, H], parchment=b["parchment"],
                         ink_threshold=b["ink_threshold"],
                         page_box=b["page_box"], region=region, fits=bool(fits))
        print(f"{name}: {path}")
        print(f"   frame {W}x{H}  parchment {b['parchment']}  ink<{b['ink_threshold']}")
        print(f"   page  {b['page_box']}")
        print(f"   BAND  region={region}  -> x{x1}..{x2}, y{y1}..{y2}  "
              f"fits_inside_frame={fits}")
        im = Image.open(path).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([x1, y1, x2, y2], outline=(255, 0, 0), width=8)
        im.resize((W // 3, H // 3), Image.LANCZOS).save(f"{OUT}/{name}_band.png")
        Image.open(path).convert("L").crop((x1, y1, x2, y2)).save(
            f"{OUT}/{name}_crop.png")
    json.dump(res, open(f"{OUT}/reaim.json", "w"), indent=1)
    print(f"\noverlays + crops in {OUT}/ — EYE THEM before the json is edited.")


if __name__ == "__main__":
    sys.exit(main())
