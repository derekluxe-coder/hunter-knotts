"""prof.py - generalised ink profiling for an arbitrary local image, in NATIVE
coordinates.  Generalises scratch/rt20/{rows,extent,band}.py off the Jessamine
frame naming so any captured page can be measured.

  rows  <img> <x0> <x1> [thresh] [gap] [minh]   -> horizontal bands (native y)
  cols  <img> <y0> <y1> [thresh] [gap] [minw]   -> vertical blobs   (native x)
  cut   <img> <x0> <y0> <x1> <y1> <out> [scale] -> write a magnified crop
"""
import sys

import numpy as np
from PIL import Image


def rows(path, x0, x1, thresh=0.004, gap=6, minh=10):
    im = Image.open(path).convert("L")
    a = np.asarray(im.crop((x0, 0, x1, im.height)), dtype=np.uint8)
    ink = (a < 128).mean(axis=1)
    on = ink > thresh
    bands, st = [], None
    for y in range(len(on)):
        if on[y] and st is None:
            st = y
        elif not on[y] and st is not None:
            bands.append([st, y]); st = None
    if st is not None:
        bands.append([st, len(on)])
    m = []
    for b in bands:
        if m and b[0] - m[-1][1] <= gap:
            m[-1][1] = b[1]
        else:
            m.append(b)
    m = [b for b in m if b[1] - b[0] >= minh]
    print("%s  x %d..%d  size=%dx%d" % (path, x0, x1, im.width, im.height))
    for i, (a0, a1) in enumerate(m):
        print("  row %3d  native_y %5d..%5d  h=%3d" % (i, a0, a1, a1 - a0))
    return m


def cols(path, y0, y1, thresh=0.02, gap=28, minw=18):
    im = Image.open(path).convert("L")
    a = np.asarray(im.crop((0, y0, im.width, y1)), dtype=np.uint8)
    ink = (a < 128).mean(axis=0)
    on = ink > thresh
    runs, st = [], None
    for x in range(len(on)):
        if on[x] and st is None:
            st = x
        elif not on[x] and st is not None:
            runs.append([st, x]); st = None
    if st is not None:
        runs.append([st, len(on)])
    m = []
    for r in runs:
        if m and r[0] - m[-1][1] <= gap:
            m[-1][1] = r[1]
        else:
            m.append(r)
    m = [r for r in m if r[1] - r[0] >= minw]
    print("%s  y %d..%d  width=%d" % (path, y0, y1, im.width))
    for i, (s, e) in enumerate(m):
        print("  blob %2d  native_x %5d..%5d  w=%4d" % (i, s, e, e - s))
    return m


def cut(path, x0, y0, x1, y1, out, scale=None):
    im = Image.open(path)
    b = im.crop((x0, y0, x1, y1))
    s = float(scale) if scale else min(4.0, 1500.0 / max(1, b.width))
    b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS).save(out, quality=95)
    print("wrote %s  %dx%d from native %d,%d,%d,%d  scale=%.2f"
          % (out, int(b.width * s), int(b.height * s), x0, y0, x1 - x0, y1 - y0, s))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "rows":
        rows(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]),
             *[float(v) if i == 0 else int(v) for i, v in enumerate(sys.argv[5:])])
    elif cmd == "cols":
        cols(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]),
             *[float(v) if i == 0 else int(v) for i, v in enumerate(sys.argv[5:])])
    elif cmd == "cut":
        cut(sys.argv[2], *[int(v) for v in sys.argv[3:7]], sys.argv[7],
            sys.argv[8] if len(sys.argv) > 8 else None)
