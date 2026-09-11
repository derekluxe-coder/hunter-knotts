"""Native-coordinate GRID over a crop: x ticks along the top, y ticks down the left,
labelled in the page's own pixels. The safe form of 'measure it by eye' -- whatever
scale the crop is displayed at, the printed number is native."""
import sys
from PIL import Image, ImageDraw

src, x0, y0, x1, y1, out = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]),
                            int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
step = int(sys.argv[7]) if len(sys.argv) > 7 else 100
scale = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0

im = Image.open(src).crop((x0, y0, x1, y1)).convert("RGB")
if scale != 1.0:
    im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.LANCZOS)
w, h = im.size
L, T = 62, 26
canvas = Image.new("RGB", (w + L, h + T), "white")
canvas.paste(im, (L, T))
d = ImageDraw.Draw(canvas)
for nx in range(x0 - (x0 % step) + step, x1, step):
    px = L + int((nx - x0) * scale)
    big = (nx % (step * 5) == 0)
    d.line([(px, T), (px, T + h)], fill=(255, 60, 60) if big else (255, 200, 200))
    d.text((px + 2, 2), str(nx), fill=(0, 0, 0))
for ny in range(y0 - (y0 % step) + step, y1, step):
    py = T + int((ny - y0) * scale)
    big = (ny % (step * 5) == 0)
    d.line([(L, py), (L + w, py)], fill=(60, 60, 255) if big else (200, 200, 255))
    d.text((2, py - 6), str(ny), fill=(0, 0, 0))
canvas.save(out, quality=95)
print("WROTE", out, canvas.size)
