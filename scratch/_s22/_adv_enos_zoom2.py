from PIL import Image
im = Image.open("scratch/_s22/cert_1906_enos.jpg")
c = im.crop((2190, 2160, 2920, 2290))
c = c.resize((c.width * 6, c.height * 6), Image.LANCZOS)
c.save("scratch/_s22/_adv_ez_burial_big.png")
print("burial_big", c.size)

d = im.crop((1250, 1740, 2150, 1870))
d = d.resize((d.width * 5, d.height * 5), Image.LANCZOS)
d.save("scratch/_s22/_adv_ez_father_big.png")
print("father_big", d.size)

e = im.crop((1300, 1990, 2150, 2120))
e = e.resize((e.width * 5, e.height * 5), Image.LANCZOS)
e.save("scratch/_s22/_adv_ez_mother_big.png")
print("mother_big", e.size)
