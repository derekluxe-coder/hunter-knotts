import os
from PIL import Image
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5).convert('L')
w, h = im.size
# wider vertical context to catch descenders from the line above
box = (int(w*0.385), int(h*0.586), int(w*0.475), int(h*0.624))
c = im.crop(box)
print('native', c.size)
c = c.resize((c.size[0]*8, c.size[1]*8), Image.NEAREST)
c.convert('RGB').save(os.path.join(OUT, 'd_year_raw.jpg'), quality=98)
print('saved raw', c.size)
c2 = im.crop(box).resize((box[2]-box[0])*8 and ((box[2]-box[0])*8, (box[3]-box[1])*8), Image.LANCZOS)
c2.convert('RGB').save(os.path.join(OUT, 'd_year_lanczos.jpg'), quality=98)
print('saved lanczos', c2.size)
