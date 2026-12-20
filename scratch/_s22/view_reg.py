import os, sys
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
D = os.path.join("scratch", "_s22", "wv")
fn = sys.argv[1]
im = Image.open(os.path.join(D, fn))
print(fn, im.size, im.mode)
ov = ImageOps.autocontrast(im.copy())
ov.thumbnail((1800, 1800))
out = os.path.join(D, "reg_ov_" + fn.replace(".jpg", ".png"))
ov.save(out)
print("->", out, ov.size)
