from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
recto = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p02.jpg')
W, H = recto.size
boxes = {
 'n_line1':   (int(0.13*W), int(0.100*H), int(1.00*W), int(0.140*H)),
 'n_sigblk1': (int(0.05*W), int(0.535*H), int(1.00*W), int(0.600*H)),
 'n_sigblk2': (int(0.02*W), int(0.925*H), int(1.00*W), int(0.985*H)),
}
for k, b in boxes.items():
    im = recto.crop(b); im = im.resize((im.width*3, im.height*3), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
