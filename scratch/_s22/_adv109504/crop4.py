from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
recto = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p02.jpg')
W, H = recto.size
boxes = {
 'w_word1': (int(0.30*W), int(0.186*H), int(0.50*W), int(0.212*H)),
 'w_word2': (int(0.44*W), int(0.186*H), int(0.66*W), int(0.212*H)),
}
for k, box in boxes.items():
    im = recto.crop(box)
    im = im.resize((im.width*7, im.height*7), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
