from PIL import Image

src = "scratch/_s22/invitals/wpa_leaf624.jpg"
im = Image.open(src)
W, H = im.size
print("source:", im.size, im.mode)

# Felinda row sits at roughly y=396/2000 of the displayed 1590x2000 render -> scale to original
# Displayed scale factor 1.59; row band displayed y ~ 380-415, x ~ 260-1470
top = int(370 * H / 2000)
bot = int(425 * H / 2000)
left = int(240 * W / 1590)
right = int(1500 * W / 1590)
crop = im.crop((left, top, right, bot))
crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
out = "scratch/_s22/invitals/wpa_felinda_row_x3.png"
crop.save(out)
print("row crop:", crop.size, "->", out)

# wider context: the first 6 rows
top2 = int(240 * H / 2000)
bot2 = int(430 * H / 2000)
c2 = im.crop((left, top2, right, bot2))
c2 = c2.resize((int(c2.width * 2), int(c2.height * 2)), Image.LANCZOS)
out2 = "scratch/_s22/invitals/wpa_felinda_block_x2.png"
c2.save(out2)
print("block crop:", c2.size, "->", out2)
