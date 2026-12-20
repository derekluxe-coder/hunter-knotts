#!/usr/bin/env python3
"""Cut native-resolution crops from a media page. No scaling: what is written
to disk is the page's own pixels, so the viewer sees the scan, not a resample."""
import os
import sys

from PIL import Image

ROOT = r"C:\users\derek\hunter-knotts"
OUT = os.path.join(ROOT, "scratch", "_s21", "crops")


def cut(src, name, box):
    os.makedirs(OUT, exist_ok=True)
    im = Image.open(src)
    x, y, w, h = box
    x2, y2 = min(x + w, im.size[0]), min(y + h, im.size[1])
    im.crop((max(0, x), max(0, y), x2, y2)).save(os.path.join(OUT, name + ".png"))
    print(name, (x, y, x2 - x, y2 - y), "from", im.size)


if __name__ == "__main__":
    src, name = sys.argv[1], sys.argv[2]
    cut(src, name, tuple(int(v) for v in sys.argv[3].split(",")))
