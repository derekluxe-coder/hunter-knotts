from PIL import Image, ImageOps
import sys, os

SRC = 'scratch/_s22/_v_img_3008701.jpg'
im = Image.open(SRC)
im.load()
W, H = im.size
print('size', W, H, im.mode)

out = 'scratch/_s22/_v'
os.makedirs(out, exist_ok=True)

# full overview
ov = im.resize((W // 4, H // 4), Image.LANCZOS)
ov = ImageOps.autocontrast(ov)
ov.save(out + '/ov_full.png')
print('ov_full', ov.size)

# top half and bottom half at half scale
for tag, box in [('top', (0, 0, W, H // 2)), ('bot', (0, H // 2, W, H))]:
    c = im.crop(box)
    c = c.resize((c.size[0] // 3, c.size[1] // 3), Image.LANCZOS)
    c = ImageOps.autocontrast(c)
    c.save(out + '/ov_%s.png' % tag)
    print('ov_' + tag, c.size)
