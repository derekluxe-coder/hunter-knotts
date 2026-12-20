import os
from PIL import Image
OUT = "scratch/_s22/jess/img"
im = Image.open(os.path.join(OUT, "seq177_69831.jpg"))
w, h = im.size
print("seq177", im.size)
# entry 232 WILL BOOK + 233 GENERAL INDEX TO WILLS sit in the lower half
c = im.crop((int(w * 0.05), int(h * 0.60), int(w * 0.95), int(h * 0.88)))
c = c.resize((int(c.width * 1.9), int(c.height * 1.9)), Image.LANCZOS)
c.save(os.path.join(OUT, "seq177_genindex_crop.png"))
print("saved", c.size)
