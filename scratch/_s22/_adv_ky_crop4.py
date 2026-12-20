from PIL import Image

im = Image.open('scratch/_s22/_adv_ky_leaf128.jpg')
# Renfrow-Milly at x 434-709, y 2584-2621 ; footer (124) at x 861-961, y 2667-2705
c = im.crop((240, 2560, 1260, 2730))
c = c.resize((c.width * 4, c.height * 4), Image.LANCZOS)
c.save('scratch/_s22/_adv_ky_p124_bottom.png')
print('crop', c.size)
