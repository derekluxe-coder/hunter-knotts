# band2.py - like band.py but for a LEFT page (x_off = 0, page = left 52%).
import sys
import numpy as np
from PIL import Image


def main():
    frame = int(sys.argv[1]); y0 = int(sys.argv[2]); y1 = int(sys.argv[3]); out = sys.argv[4]
    im = Image.open('scratch/jess_pr_HI_img%03d.jpg' % frame)
    w, h = im.size
    pg = im.crop((0, 0, int(w * 0.52), h))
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
    print('frame %d L  y %d..%d  page_w=%d' % (frame, y0, y1, pg.width))
    for i, (a, z) in enumerate(m):
        print('   blob %2d  native_x %4d..%4d  w=%3d' % (i, a, z, z - a))
    s = min(3.0, 1500.0 / b.width)
    b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS).save(out, quality=95)
    print('wrote', out)


main()
