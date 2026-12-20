from PIL import Image
import os
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
# leaf79: "Hunter, Henry 7, 14" at small-scale y~908, x~365-580 -> full res *3
im = Image.open(os.path.join(out, "adv_leaf79.jpg"))
c = im.crop((1050, 2650, 2273, 2810))
c = c.resize((c.size[0]*2, c.size[1]*2), Image.LANCZOS)
c.save(os.path.join(out, "adv_idx_hunter_x2.png"))
print("idx", c.size)

# leaf39: Easley entry - find roughly. make bands
im2 = Image.open(os.path.join(out, "adv_leaf39.jpg"))
im2.resize((im2.size[0]//3, im2.size[1]//3)).save(os.path.join(out, "adv_leaf39_small.png"))
print("leaf39 small done", im2.size)
