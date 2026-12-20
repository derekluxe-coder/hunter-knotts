from PIL import Image
import os
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
for n in (79, 39, 33):
    p = os.path.join(out, "adv_leaf%d.jpg" % n)
    im = Image.open(p)
    im.resize((im.size[0]//3, im.size[1]//3)).save(os.path.join(out, "adv_leaf%d_small.png" % n))
    print(n, im.size)
