"""Reproduce the band the engine ACTUALLY stages for step 5.

certify.py: pad = s.get("pad", 24)  -> step 5 has no "pad" key, so --pad 24.
reading_engine.fetch_crop: pad not None and != 0 -> pad_region(region, frac=0, mn=24).
"""
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, r'C:\users\derek\hunter-knotts\tools')
import reading_engine as re_

region = [1500, 800, 1400, 1900]
pad = 24
padded = re_.pad_region(region, frac=0, mn=pad)
print("certify pad default      :", pad)
print("region in certify_steps  :", region)
print("region ACTUALLY rendered :", padded)
x, y, w, h = padded
print("  -> x%d..%d  y%d..%d" % (x, x + w, y, y + h))

path = r'C:\users\derek\hunter-knotts\scratch\calibration\03161_03_0018.jpg'
im = Image.open(path)
print("frame:", im.size)
crop = im.crop((x, y, min(x + w, im.width), min(y + h, im.height)))
crop.save(r'C:\users\derek\hunter-knotts\out_tmp\_rev5\engine_band.png')
t = crop.copy()
t.thumbnail((900, 1300))
t.save(r'C:\users\derek\hunter-knotts\out_tmp\_rev5\engine_band_thumb.png')
print("rendered crop:", crop.size)

a = np.asarray(im.convert('L'))
ink = a < 100
X0, Y0 = x, y
X1, Y1 = min(x + w, im.width), min(y + h, im.height)
print()
print("header block rules measured on this frame: top rule y347-364, bottom rule y529-547")
print("gap from header bottom (y547) to rendered band top (y%d) = %d px" % (Y0, Y0 - 547))
rows = [yy for yy in range(Y0, Y1) if ink[yy, X0:X1].mean() < 0.9]
print("black scan-surround rows at the bottom of the rendered band:", (Y1 - 1) - rows[-1], "px")
print("ink on the rendered band's top row y=%d (x%d-%d) = %d" % (Y0, X0, X1 - 1, ink[Y0, X0:X1].sum()))
prof = ink[:, 1600:1900].sum(axis=1)
print("handwriting ink in the surname column on that top row =", prof[Y0])
print()
print("index rows of the right page (native y of the written body), from the zoomed crop:")
for label, y0, y1 in [("1 Hetzel/Ana", 580, 615), ("2 Hellwig/Mich", 632, 680),
                      ("3 Hein[z]/Magretha", 695, 740), ("4 Huppmann/Joh.Mich", 752, 800),
                      ("5 Hepfner/Vitus", 812, 855)]:
    if y1 < Y0:
        state = "WHOLLY ABOVE the rendered band - not shown to the reader"
    elif y0 < Y0 <= y1:
        state = "CUT BY the band's top edge"
    else:
        state = "inside"
    print("   row %-22s y%d-%d : %s" % (label, y0, y1, state))
