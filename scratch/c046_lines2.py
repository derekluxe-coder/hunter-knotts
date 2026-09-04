from PIL import Image
import numpy as np
im = Image.open('snap/main/media/247_NARA_W8184_Neilly_Bybee_pension_page_00296.jpg').convert('L')
a = np.array(im)[:, 150:1650]
ink = (a < 150).sum(axis=1)
sm = np.convolve(ink, np.ones(5)/5, mode='same')
# find valleys: local minima below 40th percentile in windows
import sys
vals = []
for y in range(200, 2350):
    vals.append((y, sm[y]))
arr = np.array([v for _, v in vals])
p40 = np.percentile(arr, 40)
is_valley = arr < max(p40, 3)
# group valleys into line boundaries: pick the deepest valley in each ~42px window
bounds = []
y0 = 200
while y0 < 2350:
    window = [(y, sm[y]) for y in range(y0, min(y0+46, 2350)) if sm[y] <= max(p40, 3)]
    if window:
        b = min(window, key=lambda t: t[1])[0]
        bounds.append(b)
        y0 = b + 20
    else:
        y0 += 46
for i in range(len(bounds)-1):
    print('line %02d: y=%d..%d (h=%d)' % (i, bounds[i], bounds[i+1], bounds[i+1]-bounds[i]))
