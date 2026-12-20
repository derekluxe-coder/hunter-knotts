"""Decide the children-count digit on the full-resolution scan.

Method: the page is typewritten, so character pitch is constant and every glyph
can be addressed by index. The disputed glyph is cut beside glyphs whose value
is already known FROM THE SAME PAGE AND THE SAME TYPE ELEMENT - the '3' of
'(A-304)' and the '5' of 'Oct. 15' - through the identical crop path in the same
run. That is rule 24 applied to a single character.
"""
import numpy as np
from PIL import Image

SRC = "scratch/_hw1810/leaves/leaf033_best.jpg"
full = Image.open(SRC)
gray = np.array(full.convert("L"))

BX0, BY0 = 191, 2703          # the HUNTER block, located in cut33.py
LINE_H = (2979 - 2703) / 5.0  # five typed lines in the block

# Measure pitch from the block's own ink.
blk = (gray[2703:2979, 191:2152] < 150).astype(int)
cols = blk.sum(axis=0)
sig = cols - cols.mean()
scores = []
for lag in range(15, 60):
    scores.append((float(np.dot(sig[:-lag], sig[lag:]) / (len(sig) - lag)), lag))
scores.sort(reverse=True)
print("pitch candidates:", [(round(c), l) for c, l in scores[:6]])
PITCH = scores[0][1]

# Refine the pitch against a line of known length: line 4 is
# "Sam'l Hunter, extr) Oct. 15, 1810 - Jan. 1811 (wts. Jacob Hunter," = 65 chars.
L4 = (gray[2703 + int(3 * LINE_H):2703 + int(4 * LINE_H), :] < 150).astype(int)
nz4 = np.nonzero(L4.sum(axis=0))[0]
PITCH = (nz4.max() - nz4.min()) / 64.0
X0 = float(nz4.min())
print(f"line4 ink x {nz4.min()}-{nz4.max()}  refined pitch={PITCH:.3f}  x0={X0:.1f}")


def cut(line_idx, char_idx, scale, name, pad=0.12):
    y0 = 2703 + int(line_idx * LINE_H) - 4
    y1 = 2703 + int((line_idx + 1) * LINE_H) + 2
    x0 = int(round(X0 + (char_idx - pad) * PITCH))
    x1 = int(round(X0 + (char_idx + 1 + pad) * PITCH))
    c = full.crop((x0, y0, x1, y1))
    big = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    big.save(f"scratch/_hw1810/{name}.png")
    print(f"  {name:16s} line{line_idx} char{char_idx} box={(x0,y0,x1,y1)} -> {big.size}")
    return big


print("cutting:")
d = cut(1, 43, 10, "f_disputed")     # 'my _ ch.'
k3 = cut(0, 17, 10, "f_known3")      # '3' of (A-304)
k5 = cut(3, 26, 10, "f_known5")      # '5' of Oct. 15

# One composite so all three are compared at identical scale, side by side.
gap = 40
W = d.width + k3.width + k5.width + gap * 2
H = max(d.height, k3.height, k5.height)
sheet = Image.new("RGB", (W, H), "white")
x = 0
for img in (d, k3, k5):
    sheet.paste(img.convert("RGB"), (x, 0))
    x += img.width + gap
sheet.save("scratch/_hw1810/f_compare.png")
print("composite:", sheet.size, "order = DISPUTED | KNOWN-3 | KNOWN-5")
