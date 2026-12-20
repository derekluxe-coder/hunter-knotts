import os
from PIL import Image, ImageOps

OUT = r'scratch/_s22/_adv_view'
os.makedirs(OUT, exist_ok=True)

def save(im, name):
    p = os.path.join(OUT, name)
    im.save(p, quality=92)
    print(name, im.size)

def prep(src, tag, halves=True, rotate=0):
    im = Image.open(src)
    if rotate:
        im = im.rotate(rotate, expand=True)
    w, h = im.size
    # full view
    sc = 1400.0 / max(w, h)
    if sc < 1:
        full = im.resize((int(w*sc), int(h*sc)), Image.LANCZOS)
    else:
        full = im
    save(ImageOps.autocontrast(full.convert('L')).convert('RGB'), '%s_full.jpg' % tag)
    if halves:
        # top / bottom halves at larger scale
        for i, box in enumerate([(0, 0, w, int(h*0.55)), (0, int(h*0.45), w, h)]):
            crop = im.crop(box)
            cw, ch = crop.size
            s = 1500.0 / max(cw, ch)
            if s < 1:
                crop = crop.resize((int(cw*s), int(ch*s)), Image.LANCZOS)
            save(ImageOps.autocontrast(crop.convert('L')).convert('RGB'), '%s_h%d.jpg' % (tag, i+1))

prep(r'scratch/_s22/garner_enoch_1812/p002_186445137.jpg', 'p002')
prep(r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg', 'p005')
prep(r'scratch/_s22/garner_enoch_1812/p013_186445148.jpg', 'p013')
