import os
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_view'

def zoom(src, box_frac, name, target=1600, gray=True):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    crop = im.crop((int(w*l), int(h*t), int(w*r), int(h*b)))
    cw, ch = crop.size
    s = float(target) / max(cw, ch)
    crop = crop.resize((max(1, int(cw*s)), max(1, int(ch*s))), Image.LANCZOS)
    if gray:
        crop = ImageOps.autocontrast(crop.convert('L')).convert('RGB')
    crop.save(os.path.join(OUT, name), quality=95)
    print(name, crop.size)

P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
# the year token right after "day of January ,"
zoom(P5, (0.28, 0.596, 0.52, 0.622), 'p005_zz_year.jpg')
zoom(P5, (0.08, 0.596, 0.36, 0.622), 'p005_zz_day.jpg')
P2 = r'scratch/_s22/garner_enoch_1812/p002_186445137.jpg'
zoom(P2, (0.05, 0.515, 0.45, 0.560), 'p002_zz_year.jpg')
