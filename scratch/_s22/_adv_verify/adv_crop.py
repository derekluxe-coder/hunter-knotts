from PIL import Image
import os
p = r"C:\users\derek\hunter-knotts\scratch\_s22\jess\ia_img\L19.jpg"
im = Image.open(p)
print("size", im.size, im.mode)
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
# whole page, downscaled for orientation
im.resize((im.size[0]//3, im.size[1]//3)).save(os.path.join(out, "adv_page_small.png"))
# five horizontal bands at full res
h = im.size[1]
for i in range(5):
    y0 = i*h//5
    y1 = min(h, (i+1)*h//5 + 40)
    im.crop((0, y0, im.size[0], y1)).save(os.path.join(out, "adv_band%d.png" % i))
    print("band", i, y0, y1)
