# rows.py - ink row profile of a page half, in NATIVE coordinates.
# Prints every band of consecutive rows whose ink fraction exceeds a threshold,
# so crop boxes are placed by measurement instead of by eye.
import sys
import numpy as np
from PIL import Image


def rows(frame, side, xfrac=(0.02, 0.72), thresh=0.004, gap=6, minh=10):
    im = Image.open('scratch/jess_pr_HI_img%03d.jpg' % frame).convert('L')
    w, h = im.size
    if side == 'R':
        box = (int(w * 0.50), 0, w, h)
    else:
        box = (0, 0, int(w * 0.52), h)
    page = im.crop(box)
    pw, ph = page.size
    col = page.crop((int(pw * xfrac[0]), 0, int(pw * xfrac[1]), ph))
    a = np.asarray(col, dtype=np.uint8)
    ink = (a < 128).mean(axis=1)
    on = ink > thresh
    bands, start = [], None
    for y in range(ph):
        if on[y] and start is None:
            start = y
        elif not on[y] and start is not None:
            if y - start >= 1:
                bands.append([start, y])
            start = None
    if start is not None:
        bands.append([start, ph])
    merged = []
    for b in bands:
        if merged and b[0] - merged[-1][1] <= gap:
            merged[-1][1] = b[1]
        else:
            merged.append(b)
    out = [b for b in merged if b[1] - b[0] >= minh]
    print('frame %d %s  page box=%s  page size=%dx%d  x_off=%d' % (frame, side, box, pw, ph, box[0]))
    for i, (y0, y1) in enumerate(out):
        print('  row %3d  native_y %5d..%5d  h=%3d' % (i, y0, y1, y1 - y0))
    return box[0], out


if __name__ == '__main__':
    frame = int(sys.argv[1])
    side = sys.argv[2]
    xf = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0.02, 0.72)
    rows(frame, side, xf)
