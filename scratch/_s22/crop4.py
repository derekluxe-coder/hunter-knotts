import os
from PIL import Image
OUT = "scratch/_s22/jess/ia_img"
im = Image.open(os.path.join(OUT, "L19.jpg"))
w, h = im.size
c = im.crop((int(w * 0.05), int(h * 0.215), int(w * 0.99), int(h * 0.275)))
c = c.resize((int(c.width * 3.2), int(c.height * 3.2)), Image.LANCZOS)
c.save(os.path.join(OUT, "L19_hunter_big.png"))
print("saved", c.size)
