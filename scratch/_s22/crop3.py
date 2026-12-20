import os
from PIL import Image
OUT = "scratch/_s22/jess/ia_img"
im = Image.open(os.path.join(OUT, "L19.jpg"))
w, h = im.size
print("L19", im.size)
# whole page at half scale for orientation
im.convert("L").resize((w // 2, h // 2), Image.LANCZOS).save(os.path.join(OUT, "L19_small.png"))
