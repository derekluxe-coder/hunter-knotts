import os
from PIL import Image, ImageOps
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5)
w, h = im.size
print('p005 size', im.size)
# tight on the year token
box = (int(w*0.36), int(h*0.598), int(w*0.46), int(h*0.618))
crop = im.crop(box)
print('native crop', crop.size)
crop = crop.resize((crop.size[0]*5, crop.size[1]*5), Image.LANCZOS)
crop = ImageOps.autocontrast(crop.convert('L')).convert('RGB')
crop.save(os.path.join(OUT, 'p005_zzz_year5x.jpg'), quality=96)
print('saved', crop.size)
# also grab "1876" elsewhere on same page for digit-style comparison (the sworn date line)
box2 = (int(w*0.42), int(h*0.905), int(w*0.62), int(h*0.935))
c2 = im.crop(box2)
c2 = c2.resize((c2.size[0]*4, c2.size[1]*4), Image.LANCZOS)
c2 = ImageOps.autocontrast(c2.convert('L')).convert('RGB')
c2.save(os.path.join(OUT, 'p005_zzz_1876.jpg'), quality=96)
print('saved2', c2.size)
