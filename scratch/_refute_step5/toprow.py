from PIL import Image
import numpy as np

im = Image.open(r'C:/users/derek/hunter-knotts/scratch/calibration/03161_03_0018.jpg')
g = np.asarray(im.convert('L'))
ink = g < 110

# vertical extent of the 3rd and 4th data rows in the surname column
for lo, hi, label in ((680, 790, "Heinz row zone"), (760, 860, "Huppmann row zone")):
    prof = ink[lo:hi, 1620:1900].sum(axis=1)
    nz = [lo + i for i, v in enumerate(prof) if v > 0]
    print(label, "ink rows", nz[0], "-", nz[-1])

# how much ink of each row lies above the delivered crop top (y=776)
def row_split(y_lo, y_hi, cut=776):
    a = int(ink[y_lo:min(cut, y_hi), 1600:2900].sum())
    b = int(ink[max(cut, y_lo):y_hi, 1600:2900].sum())
    return a, b

print("Heinz row (y690-770) ink above/below crop top:", row_split(690, 770))
print("Huppmann row (y770-830) ink above/below crop top:", row_split(770, 830))

top = im.crop((1476, 776, 2924, 916))
top.resize((top.width, top.height * 2), Image.LANCZOS).save(
    r'C:/users/derek/hunter-knotts/scratch/_refute_step5/delivered_top.png')
bot = im.crop((1476, 2560, 2924, 2724))
bot.save(r'C:/users/derek/hunter-knotts/scratch/_refute_step5/delivered_bottom.png')
print("rendered")
