from PIL import Image
import numpy as np
im = Image.open('snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg').convert('L')
a = np.array(im)[80:2560, 120:1700]
ink = (a < 140).sum(axis=1)
k = 31
sm = np.convolve(ink, np.ones(k)/k, mode='same')
# coarse sparkline: 58 rows of ~43px
step = 43
for i in range(0, len(sm), step):
    v = sm[i:i+step].mean()
    bar = '#' * int(v/6)
    print('y=%4d %5.0f %s' % (i+80, v, bar))
