"""Row-band finder: print every ink row-run in a native x-range, so crop boxes
are placed from the ink and not from a scaled overview (section 20's 16% error)."""
import sys
import numpy as np
from PIL import Image

src, x0, x1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
y0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
y1 = int(sys.argv[5]) if len(sys.argv) > 5 else None
thr = int(sys.argv[6]) if len(sys.argv) > 6 else 140

im = Image.open(src).convert("L")
if y1 is None:
    y1 = im.size[1]
g = np.asarray(im.crop((x0, y0, x1, y1)), dtype=np.uint8)
ink = (g < thr).mean(axis=1)
on = ink > 0.004
runs, st = [], None
for i, v in enumerate(on):
    if v and st is None:
        st = i
    elif not v and st is not None:
        runs.append((st, i - 1))
        st = None
if st is not None:
    runs.append((st, len(on) - 1))
merged = []
for a, b in runs:
    if merged and a - merged[-1][1] <= 6:
        merged[-1][1] = b
    else:
        merged.append([a, b])
print("x=%d..%d  y=%d..%d  %d row-bands" % (x0, x1, y0, y1, len(merged)))
for a, b in merged:
    if b - a < 8:
        continue
    print("  y=%d..%d  h=%d   (native y0=%d h=%d)" % (y0 + a, y0 + b, b - a + 1, y0 + a, b - a + 1))
