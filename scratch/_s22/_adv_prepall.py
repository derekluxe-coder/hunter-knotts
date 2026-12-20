import os, glob
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_all'
os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob(r'scratch/_s22/garner_enoch_1812/*.jpg')):
    tag = os.path.basename(f)[:4]
    im = Image.open(f)
    w, h = im.size
    s = 1500.0 / max(w, h)
    if s < 1:
        im = im.resize((int(w*s), int(h*s)), Image.LANCZOS)
    im = ImageOps.autocontrast(im.convert('L')).convert('RGB')
    out = os.path.join(OUT, tag + '_v.jpg')
    im.save(out, quality=90)
    print(out, im.size)
