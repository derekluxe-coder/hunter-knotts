from PIL import Image
import os
p = r"C:\users\derek\hunter-knotts\scratch\_s22\jess\ia_img\L19.jpg"
im = Image.open(p)
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
# Hunter entry approx y 700-810 at full res, x 180-2200
c = im.crop((180, 690, 2250, 820))
c = c.resize((c.size[0]*2, c.size[1]*2), Image.LANCZOS)
c.save(os.path.join(out, "adv_hunter_x2.png"))
print("hunter_x2", c.size)
# tail half only, bigger
c2 = im.crop((150, 740, 1400, 810))
c2 = c2.resize((c2.size[0]*3, c2.size[1]*3), Image.LANCZOS)
c2.save(os.path.join(out, "adv_hunter_tail_x3.png"))
print("tail_x3", c2.size)
# first line only
c3 = im.crop((180, 690, 2250, 755))
c3 = c3.resize((int(c3.size[0]*1.6), int(c3.size[1]*1.6)), Image.LANCZOS)
c3.save(os.path.join(out, "adv_hunter_line1.png"))
print("line1", c3.size)
