# band.py - cut a horizontal band of a page half at native y, full page width,
# and also print the column ink profile so a single word's x extent can be measured.
import sys
import numpy as np
from PIL import Image


def page(frame, side):
    im = Image.open('scratch/jess_pr_HI_img%03d.jpg' % frame)
    w, h = im.size
    box = (int(w * 0.50), 0, w, h) if side == 'R' else (0, 0, int(w * 0.52), h)
    return im.crop(box), box[0]


def main():
    frame = int(sys.argv[1]); side = sys.argv[2]
    y0 = int(sys.argv[3]); y1 = int(sys.argv[4])
    out = sys.argv[5]
    pg, xoff = page(frame, side)
    b = pg.crop((0, y0, pg.width, y1))
    g = np.asarray(b.convert('L'), dtype=np.uint8)
    ink = (g < 128).mean(axis=0)
    on = ink > 0.02
    runs = []; st = None
    for x in range(len(on)):
        if on[x] and st is None: st = x
        elif not on[x] and st is not None:
            runs.append([st, x]); st = None
    if st is not None: runs.append([st, len(on)])
    m = []
    for r in runs:
        if m and r[0] - m[-1][1] <= 28: m[-1][1] = r[1]
        else: m.append(r)
    m = [r for r in m if r[1] - r[0] >= 18]
    print('frame %d %s  y %d..%d  x_off=%d  page_w=%d' % (frame, side, y0, y1, xoff, pg.width))
    for i, (a, z) in enumerate(m):
        print('   blob %2d  page_x %4d..%4d  (native %5d..%5d)  w=%3d'
              % (i, a, z, xoff + a, xoff + z, z - a))
    s = min(3.0, 1500.0 / b.width)
    b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS).save(out, quality=95)
    print('wrote', out, 'scale=%.2f' % s)


main()
