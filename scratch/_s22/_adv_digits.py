import os
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5)
w, h = im.size

def cut(name, l, t, r, b, mult=4):
    c = im.crop((int(w*l), int(h*t), int(w*r), int(h*b)))
    c = c.resize((c.size[0]*mult, c.size[1]*mult), Image.LANCZOS)
    c = ImageOps.autocontrast(c.convert('L')).convert('RGB')
    c.save(os.path.join(OUT, name), quality=96)
    print(name, c.size)

# marriage year line "A. D. 18 13, by John Shockley"
cut('d_marryear.jpg', 0.10, 0.572, 0.40, 0.596)
# sworn date near bottom "this 13th day of January A.D. 1876"
cut('d_sworn.jpg', 0.42, 0.895, 0.98, 0.945)
# death line whole
cut('d_deathline.jpg', 0.08, 0.594, 0.45, 0.622)
