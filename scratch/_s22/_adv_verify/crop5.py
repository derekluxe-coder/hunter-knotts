from PIL import Image
im = Image.open('scratch/_s22/_adv_verify/my_n624.jpg')
a = im.crop((940, 588, 1200, 648))
a = a.resize((a.width * 8, a.height * 8), Image.LANCZOS)
a.save('scratch/_s22/_adv_verify/age2_x8.png')
print('age2', a.size)
# sex/color
s = im.crop((860, 588, 1010, 648))
s = s.resize((s.width * 9, s.height * 9), Image.LANCZOS)
s.save('scratch/_s22/_adv_verify/sexcolor_x9.png')
print('sexcolor', s.size)
