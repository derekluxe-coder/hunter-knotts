from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
verso = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p01.jpg')
W, H = verso.size
cert = verso.crop((int(0.52*W), 0, W, H))
cert = cert.rotate(-90, expand=True)   # text reads bottom-to-top -> rotate
cert.save(os.path.join(out, 'cert_rot.png'))
print('cert_rot', cert.size)
cw, ch = cert.size
half1 = cert.crop((0, 0, cw, ch//2)); half1 = half1.resize((int(half1.width*1.6), int(half1.height*1.6)), Image.LANCZOS)
half2 = cert.crop((0, ch//2, cw, ch)); half2 = half2.resize((int(half2.width*1.6), int(half2.height*1.6)), Image.LANCZOS)
half1.save(os.path.join(out, 'cert_rot_a.png')); half2.save(os.path.join(out, 'cert_rot_b.png'))
print(half1.size, half2.size)
