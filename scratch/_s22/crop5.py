import os
from PIL import Image
OUT = "scratch/_s22/jess/ia_img"
im = Image.open(os.path.join(OUT, "L25.jpg"))
w, h = im.size
print("L25", im.size)
im.convert("L").resize((w // 2, h // 2), Image.LANCZOS).save(os.path.join(OUT, "L25_small.png"))
