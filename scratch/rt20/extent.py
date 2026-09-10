# extent.py - column ink profile over a whole page half, to find where the written
# text actually starts and ends in NATIVE x.  The first round of RT0020 crops was cut
# from eyeballed overview coordinates and clipped the right-hand end of every line and
# the money columns; three blind readers said so independently.  Measure, don't guess.
import sys
import numpy as np
from PIL import Image


def main():
    frame = int(sys.argv[1]); side = sys.argv[2]
    y0 = int(sys.argv[3]); y1 = int(sys.argv[4])
    im = Image.open('scratch/jess_pr_HI_img%03d.jpg' % frame).convert('L')
    w, h = im.size
    box = (int(w * 0.50), 0, w, h) if side == 'R' else (0, 0, int(w * 0.52), h)
    pg = im.crop(box)
    b = pg.crop((0, y0, pg.width, min(y1, pg.height)))
    a = np.asarray(b, dtype=np.uint8)
    ink = (a < 120).mean(axis=0)
    on = ink > 0.006
    runs = []; st = None
    for x in range(len(on)):
        if on[x] and st is None: st = x
        elif not on[x] and st is not None:
            runs.append([st, x]); st = None
    if st is not None: runs.append([st, len(on)])
    m = []
    for r in runs:
        if m and r[0] - m[-1][1] <= 60: m[-1][1] = r[1]
        else: m.append(r)
    m = [r for r in m if r[1] - r[0] >= 25]
    xoff = box[0]
    print('frame %d %s  y %d..%d  page_w=%d  x_off=%d' % (frame, side, y0, y1, pg.width, xoff))
    for i, (s, e) in enumerate(m):
        print('   col %2d  page_x %4d..%4d   native_x %5d..%5d   w=%4d'
              % (i, s, e, xoff + s, xoff + e, e - s))
    if m:
        print('   TEXT SPAN page_x %d..%d  native_x %d..%d'
              % (m[0][0], m[-1][1], xoff + m[0][0], xoff + m[-1][1]))


main()
