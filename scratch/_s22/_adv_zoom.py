import os
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_view'
os.makedirs(OUT, exist_ok=True)

def zoom(src, box_frac, name, target=1500):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    crop = im.crop((int(w*l), int(h*t), int(w*r), int(h*b)))
    cw, ch = crop.size
    s = float(target) / max(cw, ch)
    crop = crop.resize((max(1,int(cw*s)), max(1,int(ch*s))), Image.LANCZOS)
    crop = ImageOps.autocontrast(crop.convert('L')).convert('RGB')
    p = os.path.join(OUT, name)
    crop.save(p, quality=95)
    print(name, crop.size)

P2 = r'scratch/_s22/garner_enoch_1812/p002_186445137.jpg'
zoom(P2, (0.03, 0.44, 0.52, 0.60), 'p002_z_died.jpg')
zoom(P2, (0.03, 0.25, 0.52, 0.48), 'p002_z_name.jpg')
zoom(P2, (0.50, 0.03, 1.00, 0.20), 'p002_z_right.jpg')
