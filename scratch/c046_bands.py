from PIL import Image
import numpy as np
im = Image.open('snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg').convert('L')
a = np.array(im)
print('page:', a.shape)
# ink = dark pixels; row profile
ink = (a < 128).sum(axis=1)
# smooth
k = 15
sm = np.convolve(ink, np.ones(k)/k, mode='same')
# find bands of consecutive rows with ink above threshold
thr = max(8, sm.max()*0.06)
rows = sm > thr
bands = []
start = None
for i, v in enumerate(rows):
    if v and start is None: start = i
    if not v and start is not None:
        if i - start > 12: bands.append((start, i))
        start = None
if start is not None: bands.append((start, len(rows)))
# merge bands separated by < 25 px
merged = []
for b in bands:
    if merged and b[0] - merged[-1][1] < 25: merged[-1] = (merged[-1][0], b[1])
    else: merged.append(list(b))
for m in merged: print('band y=%d..%d  h=%d  ink=%d' % (m[0], m[1], m[1]-m[0], int(sm[m[0]:m[1]].max())))
