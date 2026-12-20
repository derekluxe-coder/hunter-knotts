import os
from PIL import Image
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5).convert('L')
w, h = im.size
for i, t in enumerate([0.528, 0.538]):
    box = (int(w*0.30), int(h*t), int(w*0.72), int(h*(t+0.024)))
    c = im.crop(box)
    c = c.resize((c.size[0]*5, c.size[1]*5), Image.LANCZOS)
    c.convert('RGB').save(os.path.join(OUT, 'p5_11th_%d.jpg' % i), quality=98)
    print(i, t, c.size)
