from PIL import Image
im = Image.open('scratch/_s22/_adv_verify/my_n624.jpg')

# right half of the Felinda row, tall enough not to clip
r = im.crop((1150, 588, 2400, 648))
r = r.resize((r.width * 5, r.height * 5), Image.LANCZOS)
r.save('scratch/_s22/_adv_verify/felinda_right_x5.png')
print('right', r.size)

# left+mid of the row
l = im.crop((330, 588, 1250, 648))
l = l.resize((l.width * 5, l.height * 5), Image.LANCZOS)
l.save('scratch/_s22/_adv_verify/felinda_left_x5.png')
print('left', l.size)

# page header top-right
h = im.crop((1600, 260, 2450, 360))
h = h.resize((h.width * 4, h.height * 4), Image.LANCZOS)
h.save('scratch/_s22/_adv_verify/header_x4.png')
print('header', h.size)
