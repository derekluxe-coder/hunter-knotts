import numpy as np
from PIL import Image

g = np.asarray(Image.open('scratch/matricula/03160_08_0029.jpg').convert('L')).astype(np.int16)
IX1, IY1, IX2, IY2 = 2272, 550, 2437, 590

print("=== TOP: rows above ink bbox, x span 2272..2437 ===")
for k in range(1, 55):
    row = g[IY1 - k, IX1:IX2]
    n151 = int((row < 151).sum())
    n170 = int((row < 170).sum())
    mark = "  <-- FIRST REAL INK" if n151 > 0 else ""
    if n151 > 0 or k >= 45:
        print(" k=%2d y=%d min=%3d px_lt151=%3d px_lt170=%3d%s" % (k, IY1 - k, row.min(), n151, n170, mark))
    if n151 > 0:
        break

print("=== BOTTOM: rows below ink bbox ===")
for k in range(1, 25):
    row = g[IY2 + k, IX1:IX2]
    n151 = int((row < 151).sum())
    n170 = int((row < 170).sum())
    mark = "  <-- FIRST REAL INK" if n151 > 0 else ""
    print(" k=%2d y=%d min=%3d px_lt151=%3d px_lt170=%3d%s" % (k, IY2 + k, row.min(), n151, n170, mark))
    if n151 > 0:
        break
