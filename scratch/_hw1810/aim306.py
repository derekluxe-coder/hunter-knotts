"""Cut candidate target and control regions on page 306 and render them for eye check.

'Fits' is not 'aims' - every region below is LOOKED AT before it is handed to a
reader, so a control cannot be mis-specified and a target cannot be off by a line.
"""
from PIL import Image

SRC = "snap/main/media/392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p306_heirs_signature_probate.jpg"
im = Image.open(SRC)
print("page", im.size)

REGIONS = {
    # x, y, w, h  (native px)
    "target_threechildren": (300, 370, 1800, 640),
    "ctrl_testament":       (300, 1690, 700, 130),
    "ctrl_october":         (300, 1900, 900, 130),
    "ctrl_roberts":         (290, 2330, 700, 130),
    "sig_block":            (290, 2150, 1800, 520),
    "probate_block":        (290, 2660, 1820, 720),
}

for name, (x, y, w, h) in REGIONS.items():
    c = im.crop((x, y, x + w, y + h))
    s = 3 if w < 1000 else 2
    c.resize((c.width * s, c.height * s), Image.LANCZOS).save(
        f"scratch/_hw1810/aim_{name}.png")
    print(f"  {name:24s} region={x},{y},{w},{h}  -> {c.size} at {s}x")
