"""Ink-segment word candidates on 216_folio97_1777 and rank by foreign ink.

The frame's PAGE XML has 126 TextLine and ZERO Word elements, so every control
card cut so far got its word box from a guess. This segments words from the
LINE'S OWN INK (polygon-masked), then measures how much ink inside a tight crop
belongs to some other line. A single-word control is only safe at ~0% foreign.
Candidates inside the step-1 target region are excluded outright.
"""
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw
import numpy as np

STEM = '216_folio97_1777'
REG = (1840, 995, 2820, 1280)          # x1,y1,x2,y2 of the step-1 target
THR = 60                                # ink threshold; page ink is very dark
MIN_W, MAX_W = 110, 420                 # 4+ letters, not a whole phrase

img = Image.open('scratch/matricula/%s.jpg' % STEM).convert('L')
a = np.asarray(img)
W, H = img.size
root = ET.parse('scratch/tk_results/%s.page.xml' % STEM).getroot()
ns = root.tag.split('}')[0].strip('{')

lines = []
for tl in root.iter('{%s}TextLine' % ns):
    pts = [tuple(map(int, q.split(',')))
           for q in tl.find('.//{%s}Coords' % ns).get('points').split()]
    te = tl.find('.//{%s}TextEquiv/{%s}Unicode' % (ns, ns))
    lines.append((pts, ((te.text or '') if te is not None else '').strip()))

masks = []
for pts, _ in lines:
    m = Image.new('1', (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    masks.append(np.asarray(m))
ink = a < THR

cands = []
for i, (pts, txt) in enumerate(lines):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x1, y1, x2, y2 = min(xs), min(ys), max(xs), max(ys)
    outside_region = (x2 < REG[0] or x1 > REG[2] or y2 < REG[1] or y1 > REG[3])
    if not outside_region:
        continue
    own = masks[i]
    mine = ink & own                      # this line's ink only
    cols = mine[y1:y2 + 1, x1:x2 + 1].sum(axis=0)
    if cols.sum() == 0:
        continue
    gaps = cols == 0
    segs, s = [], None
    for k, g in enumerate(gaps):
        if not g and s is None:
            s = k
        if g and s is not None:
            if (k - s) > 8:
                segs.append((s, k))
            s = None
    if s is not None and (len(gaps) - s) > 8:
        segs.append((s, len(gaps)))
    merged = []
    for s0, s1 in segs:
        if merged and (s0 - merged[-1][1]) < 12:
            merged[-1] = (merged[-1][0], s1)
        else:
            merged.append((s0, s1))
    for s0, s1 in merged:
        if not (MIN_W <= (s1 - s0) <= MAX_W):
            continue
        bx1, bx2 = x1 + s0, x1 + s1
        nz = np.nonzero(mine[:, bx1:bx2].sum(axis=1))[0]
        if len(nz) == 0:
            continue
        by1, by2 = int(nz[0]), int(nz[-1])
        P = 5
        cx1, cy1 = max(0, bx1 - P), max(0, by1 - P)
        cx2, cy2 = min(W, bx2 + P), min(H, by2 + P)
        sub = ink[cy1:cy2, cx1:cx2]
        if sub.sum() < 200:
            continue
        foreign = (sub & ~own[cy1:cy2, cx1:cx2]).sum() / sub.sum()
        cands.append((foreign, txt[:42], (cx1, cy1, cx2 - cx1, cy2 - cy1),
                      int(sub.sum())))

cands.sort()
print("%-8s %-30s %-24s %s" % ("FOREIGN", "source line (machine, garbled)",
                               "crop box", "ink"))
for f, txt, b, ik in cands[:20]:
    print("  %5.1f%%  %-30s x%4d y%4d %3dx%3d  %6d  %s" % (
        f * 100, txt, b[0], b[1], b[2], b[3], ik,
        'CLEAN' if f < 0.05 else 'flag'))
