from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
verso = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p01.jpg')
W, H = verso.size
cert = verso.crop((int(0.52*W), 0, W, H)).rotate(90, expand=True)
cw, ch = cert.size
boxes = {
 'sig_initials': (int(0.15*cw), int(0.17*ch), int(0.55*cw), int(0.29*ch)),
 'sig_bottom':   (int(0.45*cw), int(0.88*ch), cw, ch),
}
for k, b in boxes.items():
    im = cert.crop(b); im = im.resize((im.width*5, im.height*5), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
