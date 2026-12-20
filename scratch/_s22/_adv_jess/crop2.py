from PIL import Image

im = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg')
W, H = im.size

# HUNTER block sits near the bottom of the page
box = (150, 2660, 2318, 2950)
c = im.crop(box)
c3 = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
c3.save('scratch/_s22/_adv_jess/hunter_x3.png')
print('hunter_x3', c3.size, 'from box', box)

# split into two halves so text is legible at full res
left = c.crop((0, 0, c.width // 2 + 120, c.height))
left = left.resize((int(left.width * 3.2), int(left.height * 3.2)), Image.LANCZOS)
left.save('scratch/_s22/_adv_jess/hunter_left.png')
print('hunter_left', left.size)

right = c.crop((c.width // 2 - 120, 0, c.width, c.height))
right = right.resize((int(right.width * 3.2), int(right.height * 3.2)), Image.LANCZOS)
right.save('scratch/_s22/_adv_jess/hunter_right.png')
print('hunter_right', right.size)
