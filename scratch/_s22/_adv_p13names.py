import os
from PIL import Image, ImageOps, ImageFilter
OUT = r'scratch/_s22/_adv_view'
P13 = r'scratch/_s22/garner_enoch_1812/p013_186445148.jpg'
im = Image.open(P13)
w, h = im.size
box = (int(w*0.06), int(h*0.265), int(w*0.45), int(h*0.400))
c = im.crop(box)
c = c.resize((c.size[0]*4, c.size[1]*4), Image.LANCZOS)
c = ImageOps.autocontrast(c.convert('L'))
c = c.filter(ImageFilter.UnsharpMask(radius=4, percent=130, threshold=2))
c.convert('RGB').save(os.path.join(OUT, 'p13_names.jpg'), quality=96)
print('saved', c.size)
