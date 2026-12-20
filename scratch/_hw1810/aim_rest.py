"""Aim the remaining target bands on pages 304 and 305, and render them for eye check."""
from PIL import Image

P304 = "snap/main/media/390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"
P305 = "snap/main/media/391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"

BANDS = [
    ("p304_willopening", P304, (300, 2200, 1780, 1190), 2),
    ("p305_upper",       P305, (120, 150, 1940, 1640), 2),
    ("p305_lower",       P305, (120, 1740, 1940, 1660), 2),
]

for name, src, (x, y, w, h), s in BANDS:
    im = Image.open(src)
    print(f"{name}: page={im.size} region={x},{y},{w},{h}")
    c = im.crop((x, y, x + w, y + h))
    c.resize((int(c.width * s * 0.55), int(c.height * s * 0.55)), Image.LANCZOS).save(
        f"scratch/_hw1810/aimr_{name}.png")
