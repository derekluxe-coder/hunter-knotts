from PIL import Image
import numpy as np
im = Image.open('snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg').convert('L')
a = np.array(im)[:, 120:1700]
ink = (a < 140).sum(axis=1)
k = 9
sm = np.convolve(ink, np.ones(k)/k, mode='same')
def lines(lo, hi, thr=6):
    out, start = [], None
    for i in range(lo, hi):
        v = sm[i] > thr
        if v and start is None: start = i
        if not v and start is not None:
            if i - start > 14: out.append((start, i))
            start = None
    return out
print("== declaration block (200-900) ==")
for i, (s, e) in enumerate(lines(200, 900)): print('L%02d y=%d..%d' % (i, s, e))
print("== affidavit block (880-2100) ==")
for i, (s, e) in enumerate(lines(880, 2100)): print('A%02d y=%d..%d' % (i, s, e))
