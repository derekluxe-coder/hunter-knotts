import numpy as np
from PIL import Image

a = np.asarray(Image.open(r'C:\users\derek\hunter-knotts\scratch\calibration\03161_03_0018.jpg').convert('L'))
ink = a < 100
x0, y0, x1, y1 = 1500, 800, 2900, 2700
rows = [y for y in range(y0, y1) if ink[y, x0:x1].mean() < 0.9]
ytop, ybot = rows[0], rows[-1]
print("band", (x0, y0, x1, y1), "frame", a.shape[::-1])
print("on-page rows inside band:", ytop, "..", ybot)
print("black-surround rows at band bottom:", (y1 - 1) - ybot, "px")

k = 0
for y in range(ytop, ybot + 1):
    if ink[y, x0:x1].sum() != 0:
        print("top clearance px:", k, "first inked row y=%d count=%d" % (y, ink[y, x0:x1].sum()))
        break
    k += 1
k = 0
for x in range(x0, x1):
    if ink[ytop:ybot + 1, x].sum() != 0:
        print("left clearance px:", k, "first inked col x=%d count=%d" % (x, ink[ytop:ybot + 1, x].sum()))
        break
    k += 1
k = 0
for x in range(x1 - 1, x0 - 1, -1):
    if ink[ytop:ybot + 1, x].sum() != 0:
        print("right clearance px:", k, "first inked col x=%d count=%d" % (x, ink[ytop:ybot + 1, x].sum()))
        break
    k += 1

for w in [(ytop, ybot + 1), (800, 2600), (800, 2611), (800, 2620)]:
    print("ink x2900-2929 over y%d-%d = %d" % (w[0], w[1] - 1, ink[w[0]:w[1], 2900:2930].sum()))
print("ink y770-799 x1500-2899 =", ink[770:800, x0:x1].sum())
print("ink y560-799 x1500-2899 =", ink[560:800, x0:x1].sum())
print("ink y347-547 x1500-2899 (header block) =", ink[347:548, x0:x1].sum())
