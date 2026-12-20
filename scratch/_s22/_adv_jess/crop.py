from PIL import Image
import sys, os

src = 'scratch/_s22/_adv_jess/verify_L33.jpg'
im = Image.open(src)
print('SOURCE', src, im.size, im.mode)
W, H = im.size

out = 'scratch/_s22/_adv_jess/full_small.png'
im.resize((W // 2, H // 2), Image.LANCZOS).save(out)
print('wrote', out, Image.open(out).size)

# top third, upscaled, to read header / printed page number
top = im.crop((0, 0, W, int(H * 0.16)))
top = top.resize((int(top.width * 1.6), int(top.height * 1.6)), Image.LANCZOS)
top.save('scratch/_s22/_adv_jess/top_head.png')
print('wrote top_head', top.size)
