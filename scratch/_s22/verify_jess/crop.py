from PIL import Image
import os

src = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess\refetch_69833.jpg"
out = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess"
im = Image.open(src)
im.load()
W, H = im.size
print("full", W, H)

# whole page, downscaled for orientation
im.resize((W // 3, H // 3), Image.LANCZOS).save(os.path.join(out, "v_full_small.png"))

# horizontal thirds at native res for reading
for i, (a, b) in enumerate([(0, 0.20), (0.17, 0.42), (0.39, 0.64), (0.61, 0.84), (0.82, 1.0)]):
    box = (0, int(H * a), W, int(H * b))
    c = im.crop(box)
    c.save(os.path.join(out, "v_band%d.png" % i))
    print("band%d" % i, box, c.size)
