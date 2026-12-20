from PIL import Image

im = Image.open('scratch/_s22/_adv_jess/verify_L33.jpg')

# last line of the Hunter block + whatever follows it to page bottom
c = im.crop((150, 2880, 1900, 3010))
c = c.resize((int(c.width * 3.2), int(c.height * 3.2)), Image.LANCZOS)
c.save('scratch/_s22/_adv_jess/hunter_lastline.png')
print('lastline', c.size)

# whole block one more time with generous margins, half width each
b = im.crop((150, 2640, 2318, 3010))
b.resize((int(b.width * 1.5), int(b.height * 1.5)), Image.LANCZOS).save(
    'scratch/_s22/_adv_jess/hunter_block15.png')
print('block15 done')

# anything at all below the Hunter block? render page bottom strip
t = im.crop((0, 2980, 2318, 3176))
t.resize((int(t.width * 1.4), int(t.height * 1.4)), Image.LANCZOS).save(
    'scratch/_s22/_adv_jess/page_bottom.png')
print('page_bottom done')
