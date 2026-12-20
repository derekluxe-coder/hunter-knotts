from PIL import Image, ImageOps
import os

SRC = 'scratch/_s22/_v_img_3008701.jpg'
im = Image.open(SRC)
im.load()
out = 'scratch/_s22/_v'
os.makedirs(out, exist_ok=True)


def raw(tag, x0, y0, x1, y1, scale=1.0):
    c = im.crop((x0, y0, x1, y1))
    w, h = c.size
    if scale != 1.0:
        c = c.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    c = ImageOps.autocontrast(c)
    c.save(out + '/' + tag + '.png')
    print(tag, (x0, y0, x1, y1), '->', c.size)


# full father-name column heading (left page far right)
raw('hdr_father_col', 2300, 300, 2720, 620, 3.0)
# line 37 left page, full width of left page
raw('L37_left', 112, 855, 2500, 935, 2.4)
# line 37 right page, full width
raw('L37_right', 2700, 855, 4900, 935, 2.4)
# tick columns rows 33-40 with header above (white/colored/sex/born)
raw('ticks', 1380, 300, 1900, 1010, 2.6)
# certification block bottom right
raw('cert', 2850, 1380, 4900, 1900, 1.6)
