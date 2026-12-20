from PIL import Image
im = Image.open('scratch/_s22/_adv_verify/my_n624.jpg')
W, H = im.size
print('full', im.size)

# whole page, downscaled for orientation
im.resize((W//3, H//3), Image.LANCZOS).save('scratch/_s22/_adv_verify/full_small.png')

# top strip (header) at full res
im.crop((0, 0, W, 420)).save('scratch/_s22/_adv_verify/header.png')

# thirds of the page at 1.5x for reading
n = 4
for i in range(n):
    y0 = int(H * i / n)
    y1 = int(H * (i + 1) / n) + 40
    y1 = min(y1, H)
    c = im.crop((0, y0, W, y1))
    c = c.resize((int(c.width * 1.4), int(c.height * 1.4)), Image.LANCZOS)
    c.save('scratch/_s22/_adv_verify/band_%d.png' % i)
    print('band', i, y0, y1, c.size)
