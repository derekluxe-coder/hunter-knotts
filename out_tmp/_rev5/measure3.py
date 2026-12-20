import numpy as np
from PIL import Image

a = np.asarray(Image.open(r'C:\users\derek\hunter-knotts\scratch\calibration\03161_03_0018.jpg').convert('L'))
ink = a < 100
cx0, cx1 = 1600, 1900
prof = ink[:, cx0:cx1].sum(axis=1)
print("y : ink in right-page Familien-Namen column (x1600-1899)")
for y in range(548, 880, 4):
    bar = "#" * int(prof[y] / 3)
    mark = "   <== BAND TOP" if y == 800 else ""
    print("%4d %4d %s%s" % (y, prof[y], bar, mark))
