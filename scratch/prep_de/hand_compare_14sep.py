#!/usr/bin/env python
"""Side-by-side hand comparison: the step-1 target frame vs the nearest
same-scan-settings 1777 frame already on disk.

Purpose: Derek asked for the folio ADJACENT to folio 97 so a control could be
cut in the SAME SCRIBE'S HAND. The adjacent folio cannot currently be located
(the '216' prefix maps to no frame numbering in any volume map; three
hypotheses were tested and refuted by pixel comparison). But same-hand is the
actual requirement, and 03160_08_0026 -- titled '08_0026_folios46-47.jpg' in
the Transkribus collection, i.e. a 1777 folio pair from the same series -- is
the closest of all 326 local frames by signature and is already on disk.

If the hand matches, it is a legitimate control source: same scribe, different
page, zero fetching, zero credits. If it does not match, it is discarded --
this script only renders the evidence; the eye decides.
"""
from PIL import Image

PAIRS = [
    ("scratch/matricula/216_folio97_1777.jpg", (200, 850, 1500, 1120),
     "_hand_target_14sep.jpg", "TARGET folio 97"),
    ("scratch/matricula/03160_08_0026.jpg", (200, 850, 1500, 1120),
     "_hand_neighbour_14sep.jpg", "03160_08_0026 (folios 46-47)"),
]

for path, box, out, label in PAIRS:
    im = Image.open(path).convert("L")
    w, h = im.size
    x0, y0, x1, y1 = box
    x1, y1 = min(x1, w), min(y1, h)
    crop = im.crop((x0, y0, x1, y1))
    crop = crop.resize((crop.size[0] * 2, crop.size[1] * 2), Image.LANCZOS)
    crop.save(f"scratch/prep_de/{out}", quality=95)
    print(f"{label:34} {w}x{h}  band [{x0},{y0},{x1-x0},{y1-y0}] "
          f"-> {crop.size[0]}x{crop.size[1]}  scratch/prep_de/{out}")
