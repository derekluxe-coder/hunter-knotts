from PIL import Image
im = Image.open('scratch/_s22/_adv_verify/my_n624.jpg')
W, H = im.size
# full_small was H/3; the Felinda row sat near y=204 in the 1062-tall small image
# -> roughly y=612 full res. Take a generous band and upscale hard.
band = im.crop((300, 380, 2400, 680))
band = band.resize((band.width * 3, band.height * 3), Image.LANCZOS)
band.save('scratch/_s22/_adv_verify/block5_x3.png')
print('block5', band.size)

# tight on just the Felinda line
row = im.crop((330, 592, 2350, 640))
row = row.resize((row.width * 4, row.height * 4), Image.LANCZOS)
row.save('scratch/_s22/_adv_verify/felinda_x4.png')
print('row', row.size)

# just the NAME field, very large
nm = im.crop((330, 585, 900, 645))
nm = nm.resize((nm.width * 6, nm.height * 6), Image.LANCZOS)
nm.save('scratch/_s22/_adv_verify/felinda_name_x6.png')
print('name', nm.size)

# header region
hd = im.crop((1500, 250, 2450, 400))
hd = hd.resize((hd.width * 3, hd.height * 3), Image.LANCZOS)
hd.save('scratch/_s22/_adv_verify/header_x3.png')
print('header', hd.size)
