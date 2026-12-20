from PIL import Image
im = Image.open('scratch/_s22/_adv_verify/my_n624.jpg')
# age column only, huge
a = im.crop((700, 590, 920, 645))
a = a.resize((a.width * 9, a.height * 9), Image.LANCZOS)
a.save('scratch/_s22/_adv_verify/age_x9.png')
print('age', a.size)
# date only, huge
d = im.crop((1150, 590, 1560, 645))
d = d.resize((d.width * 7, d.height * 7), Image.LANCZOS)
d.save('scratch/_s22/_adv_verify/date_x7.png')
print('date', d.size)
# book+page only, huge
b = im.crop((1950, 590, 2350, 645))
b = b.resize((b.width * 7, b.height * 7), Image.LANCZOS)
b.save('scratch/_s22/_adv_verify/bookpage_x7.png')
print('bookpage', b.size)
