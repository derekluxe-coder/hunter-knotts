from PIL import Image
import os
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
im = Image.open(os.path.join(out, "adv_leaf33.jpg"))
im.resize((im.size[0]//3, im.size[1]//3)).save(os.path.join(out, "adv_leaf33_small.png"))
print(im.size)
