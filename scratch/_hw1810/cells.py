"""Cut the disputed digit beside same-page, same-typeface exemplars of 3 and 5.

Rule 24 applied to a digit: the comparison only means something if glyphs whose
identity is already known are cut by the IDENTICAL path in the same run. The
exemplars come from '(A-304)' and 'Oct. 15' on this very crop, so they carry the
same scan, the same ribbon and the same degradation as the disputed glyph.
"""
from PIL import Image

SRC = "deploy/main/media/130_Henry_Hunter_will_1810_JessamineA304.jpg"
im = Image.open(SRC)

X0 = 150.0      # measured left ink margin
PITCH = 21.34   # measured character pitch

LINES = {
    "L1": (128, 164),   # HUNTER, HENRY (A-304) present wife Sarah; 2 sons Nathan & Henry
    "L2": (164, 200),   # Hunter (by my present wife) wunder age; my ? ch. by my 1st. wife
    "L3": (200, 236),   # Wm. Hunter, Chas. Hunter & Peggy Bartlet (beloved & trusty fr.
    "L4": (236, 273),   # Sam'l Hunter, extr) Oct. 15, 1810 - Jan. 1811 (wts. Jacob Hunter,
    "L5": (273, 306),   # Philip Roberts & Clem? Hutcheson)
}


def cell(line, i0, i1, pad_cells=0.0, scale=14, name="out"):
    y0, y1 = LINES[line]
    x0 = X0 + (i0 - pad_cells) * PITCH
    x1 = X0 + (i1 + pad_cells) * PITCH
    box = (int(round(x0)), y0, int(round(x1)), y1)
    c = im.crop(box)
    big = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    big.save(f"scratch/_hw1810/{name}.png")
    print(f"{name:22s} {line} chars[{i0}:{i1}] box={box} -> {big.size}")
    return box


# The disputed glyph: L2 index 43 ("my _ ch.")
cell("L2", 43, 44, 0.15, 14, "disputed_digit")
# Context around it, so the index mapping can be checked by eye.
cell("L2", 38, 50, 0.0, 8, "disputed_context")

# Known 3 — the '3' of '(A-304)', L1 index 17.
cell("L1", 17, 18, 0.15, 14, "known_3")
cell("L1", 13, 22, 0.0, 8, "known_3_context")

# Known 5 — the '5' of 'Oct. 15,', L4 index 26.
cell("L4", 26, 27, 0.15, 14, "known_5")
cell("L4", 19, 34, 0.0, 8, "known_5_context")
