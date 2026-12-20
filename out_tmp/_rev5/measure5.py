import numpy as np
from PIL import Image

a = np.asarray(Image.open(r'C:\users\derek\hunter-knotts\scratch\calibration\03161_03_0018.jpg').convert('L'))
ink = a < 100

print("== reviewer measured the RAW region [1500,800,1400,1900]; the engine renders it +24px ==")
for tag, (X0, Y0, X1, Y1) in [("raw region   ", (1500, 800, 2900, 2700)),
                              ("engine band  ", (1476, 776, 2924, 2724))]:
    rows = [y for y in range(Y0, Y1) if ink[y, X0:X1].mean() < 0.9]
    ytop, ybot = rows[0], rows[-1]
    # nearest-ink clearance from each edge, measured over on-page rows only
    tc = next(k for k, y in enumerate(range(ytop, ybot + 1)) if ink[y, X0:X1].sum() != 0)
    lc = next(k for k, x in enumerate(range(X0, X1)) if ink[ytop:ybot + 1, x].sum() != 0)
    rc = next(k for k, x in enumerate(range(X1 - 1, X0 - 1, -1)) if ink[ytop:ybot + 1, x].sum() != 0)
    print("%s x%d-%d y%d-%d" % (tag, X0, X1, Y0, Y1))
    print("    clearance top/left/right = %d/%d/%d px" % (tc, lc, rc))
    print("    black surround at bottom = %d px" % ((Y1 - 1) - ybot))
    print("    px to header bottom rule (y547) = %d" % (Y0 - 547))
    print("    ink in 30px just outside right edge =", ink[ytop:ybot + 1, X1:X1 + 30].sum())
    print("    ink in 30px just above top edge     =", ink[Y0 - 30:Y0, X0:X1].sum())
