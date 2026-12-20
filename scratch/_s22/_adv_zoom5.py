import os
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_view'
P13 = r'scratch/_s22/garner_enoch_1812/p013_186445148.jpg'
im = Image.open(P13)
w, h = im.size
print('p013', im.size)
box = (int(w*0.42), int(h*0.275), int(w*0.92), int(h*0.325))
c = im.crop(box)
c = c.resize((c.size[0]*3, c.size[1]*3), Image.LANCZOS)
c = ImageOps.autocontrast(c.convert('L')).convert('RGB')
c.save(os.path.join(OUT, 'p013_z_date.jpg'), quality=96)
print('date crop', c.size)

P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im5 = Image.open(P5)
w5, h5 = im5.size
b5 = (int(w5*0.40), int(h5*0.552), int(w5*0.95), int(h5*0.585))
c5 = im5.crop(b5)
c5 = c5.resize((c5.size[0]*3, c5.size[1]*3), Image.LANCZOS)
c5 = ImageOps.autocontrast(c5.convert('L')).convert('RGB')
c5.save(os.path.join(OUT, 'p005_z_marrday.jpg'), quality=96)
print('marrday crop', c5.size)
