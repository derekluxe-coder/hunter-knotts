import os
from PIL import Image
OUT = r'scratch/_s22/_adv_view'
P2 = r'scratch/_s22/garner_enoch_1812/p002_186445137.jpg'
im = Image.open(P2).convert('L')
w, h = im.size
box = (int(w*0.24), int(h*0.515), int(w*0.40), int(h*0.552))
c = im.crop(box)
print('native', c.size)
c = c.resize((c.size[0]*7, c.size[1]*7), Image.LANCZOS)
c.convert('RGB').save(os.path.join(OUT, 'w_year_raw.jpg'), quality=98)
print('saved', c.size)
