"""Crop a band at NATIVE resolution with a labelled native-x ruler drawn on it, so a
crop boundary can be read straight off the picture in the page's own coordinates.

This is the safe version of "measure it by eye": the error section 20 recorded came
from eyeballing an OVERVIEW that was then displayed at a further scale factor. Here
the tick labels ARE native x, so whatever the display scale, the number is right.

  tools\venv\Scripts\python.exe scratch/rt26/ruler.py <img> <x0> <y0> <x1> <y1> <out> [step]
"""
import sys

from PIL import Image, ImageDraw

src, x0, y0, x1, y1, out = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]),
                            int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
step = int(sys.argv[7]) if len(sys.argv) > 7 else 50

im = Image.open(src).crop((x0, y0, x1, y1)).convert("RGB")
w, h = im.size
band = 46
canvas = Image.new("RGB", (w, h + band), "white")
canvas.paste(im, (0, 0))
d = ImageDraw.Draw(canvas)
for nx in range(x0 - (x0 % step) + step, x1, step):
    px = nx - x0
    big = (nx % (step * 2) == 0)
    d.line([(px, 0), (px, h)], fill=(255, 0, 0) if big else (255, 170, 170), width=1)
    d.line([(px, h), (px, h + (18 if big else 9))], fill=(0, 0, 0), width=1)
    if big:
        d.text((px + 2, h + 18), str(nx), fill=(0, 0, 0))
canvas.save(out, quality=96)
print("WROTE %s  native x %d..%d  y %d..%d  (ticks every %d, labels every %d)"
      % (out, x0, x1, y0, y1, step, step * 2))
