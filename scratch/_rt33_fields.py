"""Tight, full-resolution crops of the fields this route turns on.

The certificate's ENTRIES are cursive; only the form's field labels are printed.
That matters more than anything else on this page, because record/policy.json
sends handwriting to two blind reader families and cowork-fable is
credit-blocked tonight. These crops exist so the hand can be judged at
magnification and so the blind run can be staged from the FULL-RESOLUTION file.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
im = Image.open(ROOT / "scratch" / "rt33_cap_a.jpg")
out = ROOT / "scratch" / "rt33_crops"
out.mkdir(parents=True, exist_ok=True)

# Boxes in FULL-RES pixel coords, derived from the overview by scale
# (overview 1600x1311 -> full 3991x3271, factor ~2.494).
BOXES = {
    "a_fullname":    (480, 780, 2400, 960),
    "b_spouse":      (480, 1200, 1650, 1360),
    "c_birthdate":   (480, 1330, 1650, 1500),
    "d_parents":     (470, 1950, 1660, 2600),
    "e_informant":   (470, 2600, 1660, 2850),
    "f_place_top":   (480, 300, 1700, 560),
    "g_deathdate":   (1640, 1020, 3050, 1180),
}

for name, box in BOXES.items():
    c = im.crop(box)
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    p = out / f"{name}.jpg"
    c.save(p, quality=96)
    print(f"{p.name:18} box={box} -> {c.size}")
