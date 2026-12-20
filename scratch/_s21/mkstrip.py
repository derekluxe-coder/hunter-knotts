#!/usr/bin/env python3
"""Paste the names column beside a distant column band, at native pixels, so a
row cannot drift between the name and the figure being read. A thin black rule
marks the seam; nothing is scaled."""
import os
import sys

from PIL import Image

OUT = os.path.join(r"C:\users\derek\hunter-knotts", "scratch", "_s21", "crops")


def strip(src, name, names_x, band_x, y, h, seam=6):
    os.makedirs(OUT, exist_ok=True)
    im = Image.open(src)
    nx0, nx1 = names_x
    bx0, bx1 = band_x
    y1 = min(y + h, im.size[1])
    left = im.crop((nx0, y, nx1, y1))
    right = im.crop((bx0, y, bx1, y1))
    w = left.size[0] + seam + right.size[0]
    out = Image.new("L", (w, y1 - y), 0)
    out.paste(left.convert("L"), (0, 0))
    out.paste(right.convert("L"), (left.size[0] + seam, 0))
    out.save(os.path.join(OUT, name + ".png"))
    print(name, out.size, "names", names_x, "band", band_x, "y", (y, y1))


if __name__ == "__main__":
    a = sys.argv
    strip(a[1], a[2],
          tuple(int(v) for v in a[3].split(",")),
          tuple(int(v) for v in a[4].split(",")),
          int(a[5]), int(a[6]))
