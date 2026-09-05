from PIL import Image
import numpy as np
im = Image.open('snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg').convert('L')
a = np.array(im)[80:2560, 120:1700]  # trim scan borders
print('interior:', a.shape)
ink = (a < 140).sum(axis=1)
k = 21
sm = np.convolve(ink, np.ones(k)/k, mode='same')
thr = 10
rows = sm > thr
bands, start = [], None
for i, v in enumerate(rows):
    if v and start is None: start = i
    if not v and start is not None:
        if i - start > 15: bands.append([start, i])
        start = None
merged = []
for b in bands:
    if merged and b[0] - merged[-1][1] < 30: merged[-1] = [merged[-1][0], b[1]]
    else: merged.append(list(b))
for i, m in enumerate(merged):
    print('band %d: y=%d..%d (abs %d..%d) h=%d inkmax=%d' % (i, m[0], m[1], m[0]+80, m[1]+80, m[1]-m[0], int(sm[m[0]:m[1]].max())))
