"""Threshold sweep on the 17 Sep control card, both denominators."""
import numpy as np
import cv2
from PIL import Image

g = np.asarray(Image.open("scratch/matricula/03160_08_0029.jpg").convert("L")).astype(np.int16)
x, y, w, h = 2260, 538, 189, 64
print(f"card {w}x{h} = {w*h} px area; frame's own thr = median 211 - 60 = 151\n")
print(" thr   totink  foreign   foreign/ink   foreign/area")
for thr in (140, 151, 160, 170, 180):
    ink = (g < thr).astype(np.uint8)
    d = cv2.dilate(ink, np.ones((3, 17), np.uint8), 1)
    n, lab, _, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
    si = ink[y:y+h, x:x+w] > 0
    sl = lab[y:y+h, x:x+w]
    tot = int(si.sum())
    best = max((int(((sl == li) & si).sum()) for li in np.unique(sl[si]) if li), default=0)
    f = tot - best
    star = "  <== documented threshold" if thr == 151 else ""
    print(f" {thr:4d}  {tot:6d}  {f:6d}   {100.0*f/tot:9.4f} %  {100.0*f/(w*h):9.4f} %{star}")
