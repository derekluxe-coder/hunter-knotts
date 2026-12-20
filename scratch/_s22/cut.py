"""Cut a candidate band and render it for the eye.

House rule, learned the hard way on this project: AIM A BAND BY RENDER AND EYE,
NEVER BY ARITHMETIC. "Fits" is not "aims" - a staged crop was once bisected by
its own row boundary and read the wrong line of a census for four sessions.

usage: python scratch/_s22/cut.py <image> <x,y,w,h> <outname> [scale]
"""
import os
import sys

from PIL import Image

img, region, outname = sys.argv[1], sys.argv[2], sys.argv[3]
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
x, y, w, h = [int(v) for v in region.split(",")]

im = Image.open(img)
print("source:", im.size)
crop = im.crop((x, y, x + w, y + h))
if scale != 1.0:
    crop = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), outname + ".png")
crop.save(out)
print("wrote", out, crop.size)
