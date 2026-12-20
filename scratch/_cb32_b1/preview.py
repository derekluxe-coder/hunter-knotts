import sys; sys.path.insert(0, "scratch/_cb32_b1")
from PIL import Image, ImageDraw
from targets_b1 import CTRL, TARGETS
def cut(img, reg, pad):
    im = Image.open(img); x, y, w, h = reg
    return im.crop((max(0, x-pad), max(0, y-pad), min(im.width, x+w+pad), min(im.height, y+h+pad)))
cs = [(k, cut(c["image"], c["region"], c["pad"])) for k, c in CTRL.items()]
W = sum(c.width for _, c in cs) + 40; H = max(c.height for _, c in cs) + 30
sheet = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sheet); x = 10
for k, c in cs:
    sheet.paste(c.convert("RGB"), (x, 25)); d.text((x, 5), k, fill="red"); x += c.width + 10
sheet.save("scratch/_cb32_b1/preview/controls.png")
for t in TARGETS:
    c = cut(t["img"], t["region"], t["pad"]); c.thumbnail((1600, 1600))
    c.convert("RGB").save(f"scratch/_cb32_b1/preview/{t['id']}.jpg", quality=90)
print("ok")
