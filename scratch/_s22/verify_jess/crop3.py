from PIL import Image
import os
out = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess"
for n in ["69659", "69661", "69663", "69665"]:
    p = os.path.join(out, "tp_%s.jpg" % n)
    im = Image.open(p); im.load()
    W, H = im.size
    print(n, im.size, im.mode)
    im.resize((W // 3, H // 3), Image.LANCZOS).save(os.path.join(out, "tp_%s_small.png" % n))
