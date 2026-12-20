from PIL import Image
im = Image.open("scratch/_s22/cert_1906_enos.jpg")
W, H = im.size
print("full", im.size)

crops = {
    "name":   (1600, 580, 3100, 720),
    "dod":    (2200, 800, 3550, 950),
    "spouse": (1250, 1030, 2200, 1180),
    "age":    (900, 1300, 2200, 1440),
    "burial": (2180, 2130, 3560, 2300),
    "father": (1250, 1730, 2200, 1880),
    "mother": (1250, 1980, 2200, 2130),
    "placedeath": (1250, 1630, 2200, 1760),
    "informant": (1250, 2420, 2200, 2700),
}
for k, box in crops.items():
    c = im.crop(box)
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    p = "scratch/_s22/_adv_ez_%s.png" % k
    c.save(p)
    print(k, box, "->", c.size)
