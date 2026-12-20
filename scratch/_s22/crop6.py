import os
from PIL import Image
OUT = "scratch/_s22/jess/ia_img"
im = Image.open(os.path.join(OUT, "L25.jpg"))
w, h = im.size
c = im.crop((int(w * 0.07), int(h * 0.165), int(w * 0.70), int(h * 0.30)))
c = c.resize((int(c.width * 3.4), int(c.height * 3.4)), Image.LANCZOS)
c.save(os.path.join(OUT, "L25_price_big.png"))
print("saved", c.size)
