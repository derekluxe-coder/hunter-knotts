import os
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_view'

def zoom(src, box_frac, name, target=1600):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    crop = im.crop((int(w*l), int(h*t), int(w*r), int(h*b)))
    cw, ch = crop.size
    s = float(target) / max(cw, ch)
    crop = crop.resize((max(1, int(cw*s)), max(1, int(ch*s))), Image.LANCZOS)
    crop = ImageOps.autocontrast(crop.convert('L')).convert('RGB')
    crop.save(os.path.join(OUT, name), quality=95)
    print(name, crop.size)

P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
zoom(P5, (0.08, 0.545, 0.95, 0.605), 'p005_z_marr.jpg')
zoom(P5, (0.08, 0.595, 0.95, 0.650), 'p005_z_death.jpg')
zoom(P5, (0.08, 0.870, 0.75, 0.960), 'p005_z_attest.jpg')
