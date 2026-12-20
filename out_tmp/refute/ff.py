"""Foreign-ink fraction inside the manifest card, component-based, swept over threshold."""
import numpy as np
import cv2
from PIL import Image

g = np.asarray(Image.open('scratch/matricula/03160_08_0029.jpg').convert('L')).astype(np.int16)
H, W = g.shape
bright = g > 120
cx = np.nonzero(bright.sum(axis=0) > H * 0.3)[0]
ry = np.nonzero(bright.sum(axis=1) > W * 0.3)[0]
PX1, PY1 = int(cx.min()), int(ry.min())

CX1, CY1, CW, CH = 2260, 538, 189, 64          # manifest native card
IX1, IY1, IX2, IY2 = 2272, 550, 2437, 590      # the word's own ink bbox

print("thr | ink_in_card | foreign_in_card | foreign_pct")
for thr in (130, 140, 151, 155, 160, 165, 170, 175, 178, 185):
    ink = (g < thr).astype(np.uint8)
    d = cv2.dilate(ink, np.ones((3, 17), np.uint8), iterations=1)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
    inkb = ink > 0
    # label of the word: the component covering the centre of its ink bbox
    lid = lab[(IY1 + IY2) // 2, (IX1 + IX2) // 2]
    own = (lab == lid) & inkb
    sub_ink = inkb[CY1:CY1 + CH, CX1:CX1 + CW]
    sub_own = own[CY1:CY1 + CH, CX1:CX1 + CW]
    tot = int(sub_ink.sum())
    frn = int((sub_ink & ~sub_own).sum())
    pct = (100.0 * frn / tot) if tot else 0.0
    flag = "   <== 0.29" if abs(pct - 0.29) < 0.005 else ""
    print("%3d | %7d | %7d | %8.3f%s" % (thr, tot, frn, pct, flag))
