import os
from PIL import Image, ImageOps, ImageFilter
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5)
w, h = im.size
box = (int(w*0.400), int(h*0.5965), int(w*0.462), int(h*0.6175))
c = im.crop(box)
print('native', c.size)
c = c.resize((c.size[0]*9, c.size[1]*9), Image.LANCZOS)
c = ImageOps.autocontrast(c.convert('L'))
c = c.filter(ImageFilter.UnsharpMask(radius=5, percent=150, threshold=2))
c.convert('RGB').save(os.path.join(OUT, 'd_year_wide.jpg'), quality=97)
print('saved', c.size)
