from PIL import Image
import os
src = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess\refetch_69833.jpg"
out = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess"
im = Image.open(src); im.load()

def blow(name, box, scale=3):
    c = im.crop(box)
    w, h = c.size
    c = c.resize((w * scale, h * scale), Image.LANCZOS)
    c.save(os.path.join(out, name))
    print(name, box, "->", c.size)

# the 242 final line, clean
blow("z_e242_lastline.png", (740, 1435, 2900, 1510), 3)
# the 243 final line, clean
blow("z_e243_lastline.png", (740, 1760, 2100, 1835), 4)
# 243 header line clean
blow("z_e243_header.png", (900, 1575, 2300, 1645), 4)
