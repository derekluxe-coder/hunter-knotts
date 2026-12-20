import os
from PIL import Image
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5).convert('L')
w, h = im.size
box = (int(w*0.33), int(h*0.553), int(w*0.66), int(h*0.578))
c = im.crop(box)
print('native', c.size)
c = c.resize((c.size[0]*6, c.size[1]*6), Image.LANCZOS)
c.convert('RGB').save(os.path.join(OUT, 'p5_marrday_raw.jpg'), quality=98)
print('saved', c.size)
