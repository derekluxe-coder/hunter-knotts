from PIL import Image
import os
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
im = Image.open(os.path.join(out, "adv_leaf39.jpg"))
c = im.crop((200, 940, 1500, 1000))
c = c.resize((c.size[0]*3, c.size[1]*3), Image.LANCZOS)
c.save(os.path.join(out, "adv_easley_x3.png"))
print(c.size)
# also the Hampton (see p.66) line on page 7, and dower p.349 line
im19 = Image.open(r"C:\users\derek\hunter-knotts\scratch\_s22\jess\ia_img\L19.jpg")
c2 = im19.crop((180, 555, 1800, 615))
c2 = c2.resize((c2.size[0]*3, c2.size[1]*3), Image.LANCZOS)
c2.save(os.path.join(out, "adv_hampton_x3.png"))
print(c2.size)
