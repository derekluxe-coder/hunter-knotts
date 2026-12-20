from PIL import Image, ImageOps
import os

SRC = 'scratch/_s22/jones_matthew_R5728'
OUT = 'scratch/_s22/_adv_read'
os.makedirs(OUT, exist_ok=True)


def prep(name, tag, box, scale):
    im = Image.open(os.path.join(SRC, name))
    im.load()
    w, h = im.size
    l, t, r, b = box
    im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    im = ImageOps.autocontrast(im, cutoff=1)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    p = os.path.join(OUT, tag + '.png')
    im.save(p)
    print(tag, im.size, '->', p)


# p003: header + age/birth sentence
prep('p003_144082882.jpg', 'c_p003_head', (0.04, 0.03, 1.0, 0.16), 1.00)
prep('p003_144082882.jpg', 'c_p003_age', (0.04, 0.14, 1.0, 0.31), 1.00)
# p005: the POA name lines, and the two date lines
prep('p005_144082884.jpg', 'c_p005_name', (0.10, 0.10, 1.0, 0.19), 1.05)
prep('p005_144082884.jpg', 'c_p005_date1', (0.10, 0.34, 1.0, 0.45), 1.05)
prep('p005_144082884.jpg', 'c_p005_date2', (0.10, 0.50, 1.0, 0.61), 1.05)
