from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
recto = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p02.jpg')  # portrait, receipts
verso = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p01.jpg')  # landscape, endorsement
print('recto', recto.size, 'verso', verso.size)

W, H = recto.size
# top receipt, the amount line region (interlineation) - rows ~ 0.13-0.22
crops = {
 'r_amount': (int(0.15*W), int(0.13*H), int(0.99*W), int(0.22*H)),
 'r_jesse1': (int(0.15*W), int(0.19*H), int(0.99*W), int(0.27*H)),
 'r_sigs1':  (int(0.05*W), int(0.40*H), int(0.99*W), int(0.50*H)),
 'r_rcpt2a': (int(0.02*W), int(0.47*H), int(0.99*W), int(0.60*H)),
 'r_rcpt2b': (int(0.02*W), (0.58*H).__int__(), int(0.99*W), int(0.72*H)),
 'r_sigs2':  (int(0.02*W), int(0.68*H), int(0.99*W), int(0.80*H)),
}
for k, box in crops.items():
    im = recto.crop(box)
    im = im.resize((im.width*2, im.height*2), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)

W2, H2 = verso.size
vcrops = {
 'v_cert_top':  (int(0.52*W2), 0, W2, int(0.50*H2)),
 'v_cert_bot':  (int(0.52*W2), int(0.45*H2), W2, H2),
 'v_endorse':   (int(0.24*W2), 0, int(0.54*W2), H2),
}
for k, box in vcrops.items():
    im = verso.crop(box)
    im = im.resize((int(im.width*1.7), int(im.height*1.7)), Image.LANCZOS)
    p = os.path.join(out, k+'.png'); im.save(p); print(p, im.size)
