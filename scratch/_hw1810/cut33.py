"""Cut the HUNTER entry from the full-resolution leaf, located by its own ink.

The entry is found by segmenting text blocks rather than by assuming it sits
where it sat on the low-resolution copy.
"""
import numpy as np
from PIL import Image

SRC = "scratch/_hw1810/leaves/leaf033_best.jpg"
im = Image.open(SRC).convert("L")
a = np.array(im)
print("native", im.size)

ink = (a < 150).astype(int)
rows = ink.sum(axis=1)

# Group text lines, then group lines into paragraph blocks separated by gaps.
lines = []
cur = None
for y, v in enumerate(rows):
    if v > 4 and cur is None:
        cur = y
    elif v <= 4 and cur is not None:
        if (y - cur) >= 8:
            lines.append((cur, y))
        cur = None
if cur is not None:
    lines.append((cur, len(rows)))

print("text lines found:", len(lines))
blocks = []
cur_block = [lines[0]]
for prev, nxt in zip(lines, lines[1:]):
    gap = nxt[0] - prev[1]
    if gap > 40:
        blocks.append(cur_block)
        cur_block = [nxt]
    else:
        cur_block.append(nxt)
blocks.append(cur_block)

for i, blk in enumerate(blocks):
    y0, y1 = blk[0][0], blk[-1][1]
    print(f"block {i}: y {y0}-{y1}  lines={len(blk)}")

# The HUNTER entry is the LAST block on this page.
y0, y1 = blocks[-1][0][0] - 15, blocks[-1][-1][1] + 15
cols = ink[y0:y1, :].sum(axis=0)
nz = np.nonzero(cols)[0]
x0, x1 = int(nz.min()) - 15, int(nz.max()) + 15
print("LAST BLOCK box:", (x0, y0, x1, y1), "size", (x1 - x0, y1 - y0))

crop = Image.open(SRC).crop((x0, y0, x1, y1))
crop.save("scratch/_hw1810/hunter_entry_native.png")
for s in (2, 4):
    crop.resize((crop.width * s, crop.height * s), Image.LANCZOS).save(
        f"scratch/_hw1810/hunter_entry_x{s}.png")
print("saved crop", crop.size)
