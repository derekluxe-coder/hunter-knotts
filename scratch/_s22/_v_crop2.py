from PIL import Image, ImageOps
import os

SRC = 'scratch/_s22/_v_img_3008701.jpg'
im = Image.open(SRC)
im.load()
out = 'scratch/_s22/_v'
os.makedirs(out, exist_ok=True)

# overview scale was /4 : overview coord * 4 = full coord
def crop(tag, ox0, oy0, ox1, oy1, scale=2):
    box = (ox0 * 4, oy0 * 4, ox1 * 4, oy1 * 4)
    c = im.crop(box)
    w, h = c.size
    c = c.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    c = ImageOps.autocontrast(c)
    c.save(out + '/' + tag + '.png')
    print(tag, box, '->', c.size)

# column headers, left page
crop('hdr_left', 28, 78, 620, 150, 2.2)
# column headers, right page
crop('hdr_right', 676, 78, 1215, 150, 2.2)
# rows 33-40 left page
crop('rows_left', 28, 148, 620, 250, 2.6)
# rows 33-40 right page
crop('rows_right', 676, 148, 1215, 250, 2.6)
