import numpy as np
from PIL import Image

a = np.asarray(Image.open(r'C:\users\derek\hunter-knotts\scratch\calibration\03161_03_0018.jpg').convert('L'))
ink = a < 100

# Familien-Namen column of the RIGHT page only (clear of the x1536-1585 border rule
# and clear of the next column rule) -> pure handwriting, no table rules.
cx0, cx1 = 1600, 1900
print("row-by-row ink in the right page's Familien-Namen column x%d-%d" % (cx0, cx1))
prof = ink[:, cx0:cx1].sum(axis=1)
runs = []
inrun = False
for y in range(548, 900):
    if prof[y] > 3:
        if not inrun:
            start = y
            inrun = True
    else:
        if inrun:
            if y - start > 6:
                runs.append((start, y - 1))
            inrun = False
if inrun:
    runs.append((start, 899))
for r in runs:
    print("   name-ink run y%d-%d  (band top is y800)" % r)

print()
print("ink ON the band's top row y=800, x1600-1899 (handwriting only, no rules):",
      ink[800, cx0:cx1].sum())
print("ink in y790-799, x1600-1899 (handwriting immediately above the cut):",
      ink[790:800, cx0:cx1].sum())
print()
# how many index rows sit wholly above the band?
allruns = []
inrun = False
for y in range(548, 2600):
    if prof[y] > 3:
        if not inrun:
            start = y
            inrun = True
    else:
        if inrun:
            if y - start > 6:
                allruns.append((start, y - 1))
            inrun = False
above = [r for r in allruns if r[1] < 800]
straddle = [r for r in allruns if r[0] < 800 <= r[1]]
print("index name-rows wholly above the band:", len(above), above)
print("index name-rows straddling the band's top edge:", straddle)
print("total name-rows detected on the right page:", len(allruns))
