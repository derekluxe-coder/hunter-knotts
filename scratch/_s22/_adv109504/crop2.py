from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
recto = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p02.jpg')
W, H = recto.size
boxes = {
 'z_interline_left':  (int(0.28*W), int(0.150*H), int(0.68*W), int(0.185*H)),
 'z_interline_right': (int(0.55*W), int(0.148*H), int(0.99*W), int(0.185*H)),
 'z_jesse_name1':     (int(0.55*W), int(0.208*H), int(0.99*W), int(0.238*H)),
}
for k, box in boxes.items():
    im = recto.crop(box)
    im = im.resize((im.width*4, im.height*4), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
