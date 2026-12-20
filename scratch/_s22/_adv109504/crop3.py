from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
recto = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p02.jpg')
W, H = recto.size
boxes = {
 'y_amt_a': (int(0.28*W), int(0.185*H), int(0.66*W), int(0.222*H)),
 'y_amt_b': (int(0.60*W), int(0.185*H), int(1.00*W), int(0.222*H)),
 'y_jesse': (int(0.55*W), int(0.258*H), int(1.00*W), int(0.292*H)),
 'y_admin': (int(0.02*W), int(0.288*H), int(1.00*W), int(0.330*H)),
}
for k, box in boxes.items():
    im = recto.crop(box)
    im = im.resize((im.width*4, im.height*4), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
