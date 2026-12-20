from PIL import Image, ImageOps
import os, sys

SRC = 'scratch/_s22/jones_matthew_R5728'
OUT = 'scratch/_s22/_adv_read'
os.makedirs(OUT, exist_ok=True)

def prep(name, tag, box=None, scale=1.0, autoc=True):
    im = Image.open(os.path.join(SRC, name))
    im.load()
    if box:
        w, h = im.size
        l, t, r, b = box
        im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    if autoc:
        im = ImageOps.autocontrast(im, cutoff=1)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    # cap long edge so the viewer does not crush it further
    p = os.path.join(OUT, tag + '.png')
    im.save(p)
    print(tag, im.size, '->', p)

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'full'):
        for n in sorted(os.listdir(SRC)):
            if n.endswith('.jpg'):
                prep(n, 'full_' + n[:4], scale=0.42)
