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

# "120 f.b." and title line numerals  (line 1 of entry 242)
blow("z_e242_l1.png", (1300, 1045, 2900, 1115), 3)
# line 2: 1809-1928 ... entry 173; 1890, 1911-23
blow("z_e242_l2.png", (1000, 1100, 2900, 1165), 3)
# line 3: entry 287
blow("z_e242_l3.png", (1000, 1155, 2200, 1220), 4)
# entry 243 header line
blow("z_e243_l1.png", (900, 1580, 2400, 1650), 4)
# 243 tail: Hdw. 400 pp. 16 x 10 x 2
blow("z_e243_tail.png", (1900, 1700, 2900, 1830), 4)
