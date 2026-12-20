from PIL import Image
import os
out = 'scratch/_s22/_adv109504'
verso = Image.open('scratch/_s22/eku/jesse_hunter_estate_1869_p01.jpg')
W, H = verso.size
cert = verso.crop((int(0.52*W), 0, W, H)).rotate(90, expand=True)
cw, ch = cert.size
print('cert', cert.size)
n = 3
for i in range(n):
    a = cert.crop((0, int(ch*i/n), cw, int(ch*(i+1)/n) + (20 if i < n-1 else 0)))
    a = a.resize((int(a.width*1.9), int(a.height*1.9)), Image.LANCZOS)
    p = os.path.join(out, 'certR_%d.png' % i); a.save(p); print(p, a.size)
