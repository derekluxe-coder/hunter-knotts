import os
from PIL import Image
OUT = "scratch/_s22/jess/img"
# seq179 = printed p.166, holds entries 242 ESTATES and 243 INDEX TO ESTATES
im = Image.open(os.path.join(OUT, "seq179_69833.jpg"))
w, h = im.size
print("seq179", im.size)
c = im.crop((int(w * 0.06), int(h * 0.22), int(w * 0.93), int(h * 0.46)))
c = c.resize((int(c.width * 1.9), int(c.height * 1.9)), Image.LANCZOS)
c.save(os.path.join(OUT, "seq179_estates_crop.png"))
print("saved crop", c.size)
# header band with printed page number
hd = im.crop((0, 0, w, int(h * 0.09)))
hd = hd.resize((int(hd.width * 1.6), int(hd.height * 1.6)), Image.LANCZOS)
hd.save(os.path.join(OUT, "seq179_header.png"))
print("saved header", hd.size)
