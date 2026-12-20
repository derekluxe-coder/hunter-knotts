from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
recto = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p02.jpg')
W, H = recto.size
boxes = {
 'line1':   (int(0.13*W), int(0.075*H), int(1.00*W), int(0.115*H)),
 'sigblk1': (int(0.05*W), int(0.425*H), int(1.00*W), int(0.485*H)),
 'sigblk2': (int(0.02*W), int(0.755*H), int(1.00*W), int(0.815*H)),
}
for k, b in boxes.items():
    im = recto.crop(b); im = im.resize((im.width*3, im.height*3), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
