"""Cut tight, ink-segmented control candidates for 216_folio97_1777.

Differs from make_control.py in the one way that matters on this frame: the box
comes from the LINE'S OWN INK (polygon-masked column profile), not from a
guessed word box, and NO headroom is added beyond a 5 px margin. The frame's
TextLine polygons interleave vertically, so headroom is what dragged
neighbouring lines into every previous card.

Each card records its MEASURED foreign-ink fraction in the manifest. Expect
strings are deliberately left EMPTY here -- the eye pass assigns them, because
this frame has no Word elements and the machine transcription is garbled Latin.
"""
import json
import os
import time
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

STEM = '216_folio97_1777'
OUT = 'scratch/mcp_crops'
MANIFEST = os.path.join(OUT, 'manifest.jsonl')
SCALE = 3

# (x, y, w, h) native boxes chosen from seg_controls_13sep.py, all measured
# <=2.5% foreign ink and all clear of the target region [1840,995,980,285].
BOXES = [
    (2541, 280, 195, 52),
    (1876, 168, 131, 68),
    (929, 355, 194, 50),
    (736, 163, 201, 66),
    (370, 1542, 179, 71),
    (754, 2471, 192, 49),
    (1034, 269, 164, 60),
    (2658, 2131, 205, 60),
]

img = Image.open('scratch/matricula/%s.jpg' % STEM).convert('L')
a = np.asarray(img)
W, H = img.size
root = ET.parse('scratch/tk_results/%s.page.xml' % STEM).getroot()
ns = root.tag.split('}')[0].strip('{')
polys = []
for tl in root.iter('{%s}TextLine' % ns):
    polys.append([tuple(map(int, q.split(',')))
                  for q in tl.find('.//{%s}Coords' % ns).get('points').split()])
ink = a < 60


def foreign_fraction(x, y, w, h):
    """Fraction of ink in the box that belongs to no single dominant line."""
    best = 0.0
    sub = ink[y:y + h, x:x + w]
    tot = sub.sum()
    if tot == 0:
        return 1.0
    for pts in polys:
        m = Image.new('1', (w, h), 0)
        ImageDraw.Draw(m).polygon([(px - x, py - y) for px, py in pts], fill=1)
        own = (sub & np.asarray(m)).sum()
        best = max(best, own / tot)
    return 1.0 - best


stamp = time.strftime('%Y%m%d_%H%M%S')
rows = []
for i, (x, y, w, h) in enumerate(BOXES):
    ff = foreign_fraction(x, y, w, h)
    crop = img.crop((x, y, x + w, y + h)).resize(
        (w * SCALE, h * SCALE), Image.LANCZOS)
    name = 'ctrl_%s_%02d' % (stamp, i)
    crop.save(os.path.join(OUT, name + '.jpg'), quality=95)
    rows.append({
        "base_id": STEM,
        "delivered": stamp,
        "file": name + '.jpg',
        "native": [x, y, w, h],
        "purpose": ("CONTROL CANDIDATE %s tight ink-segmented cut, no headroom, "
                    "prescaled %dx LANCZOS, measured foreign ink %.1f%% "
                    "(neighbouring-line contamination); clear of the step-1 "
                    "target region. EXPECT UNASSIGNED -- the eye pass names the "
                    "word. CONFIRM BY EYE BEFORE USE" % (STEM, SCALE, ff * 100)),
        "region": [x, y, w, h],
        "scale": SCALE,
        "foreign_ink_pct": round(ff * 100, 2),
        "ts": time.strftime('%Y-%m-%dT%H:%M:%S'),
    })
    print("%s  x%4d y%4d %3dx%3d  foreign %5.1f%%  -> %dx%d px" % (
        name, x, y, w, h, ff * 100, w * SCALE, h * SCALE))

with open(MANIFEST, 'a', encoding='utf-8') as fh:
    for r in rows:
        fh.write(json.dumps(r, ensure_ascii=False) + '\n')
print("\n%d candidate(s) written, manifest appended. Stamp: %s" % (len(rows), stamp))
