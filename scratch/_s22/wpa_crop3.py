import os
from PIL import Image
OUT = "scratch/_s22/jess/img"
im = Image.open(os.path.join(OUT, "seq179_69833.jpg"))
w, h = im.size
c = im.crop((int(w * 0.06), int(h * 0.40), int(w * 0.93), int(h * 0.50)))
c = c.resize((int(c.width * 2.4), int(c.height * 2.4)), Image.LANCZOS)
c.save(os.path.join(OUT, "seq179_e243_tail.png"))
print("saved", c.size)
