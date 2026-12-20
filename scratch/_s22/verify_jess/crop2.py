from PIL import Image
import os

src = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess\refetch_69833.jpg"
out = r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess"
im = Image.open(src)
im.load()

# header / page number strip
im.crop((700, 400, 2900, 580)).save(os.path.join(out, "v_head.png"))

# entry 242 block, native res
c = im.crop((750, 1030, 2900, 1520))
c.save(os.path.join(out, "v_e242.png"))
print("e242", c.size)

# entry 243 block, native res
c = im.crop((750, 1500, 2900, 1830))
c.save(os.path.join(out, "v_e243.png"))
print("e243", c.size)

# entry 242 first two lines blown up 2x for the numerals
c = im.crop((900, 1040, 2900, 1230)).resize((4000, 380), Image.LANCZOS)
c.save(os.path.join(out, "v_e242_top2x.png"))

# entry 242 tail (dimensions line) 2x
c = im.crop((750, 1380, 2900, 1500)).resize((4300, 240), Image.LANCZOS)
c.save(os.path.join(out, "v_e242_tail2x.png"))

# entry 243 dims 2x
c = im.crop((750, 1680, 2900, 1830)).resize((4300, 300), Image.LANCZOS)
c.save(os.path.join(out, "v_e243_tail2x.png"))
