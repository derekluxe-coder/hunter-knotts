from PIL import Image
im = Image.open("scratch/_s22/cert_1906_enos.jpg")
print("full", im.size, im.mode)
w, h = im.size
im.resize((w // 3, h // 3), Image.LANCZOS).save("scratch/_s22/_adv_enos_full.png")
# top band (name, dates, place)
im.crop((0, 0, w, int(h * 0.42))).save("scratch/_s22/_adv_enos_top.png")
# middle band (parents / birthplace)
im.crop((0, int(h * 0.30), w, int(h * 0.72))).save("scratch/_s22/_adv_enos_mid.png")
# bottom band
im.crop((0, int(h * 0.62), w, h)).save("scratch/_s22/_adv_enos_bot.png")
for n in ["_adv_enos_full.png", "_adv_enos_top.png", "_adv_enos_mid.png", "_adv_enos_bot.png"]:
    x = Image.open("scratch/_s22/" + n)
    print(n, x.size, x.mode)
