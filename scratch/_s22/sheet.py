import os, sys, glob
from PIL import Image, ImageOps, ImageDraw

folder = sys.argv[1]
out = sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
count = int(sys.argv[4]) if len(sys.argv) > 4 else 12
cols = 4
cell = 460

files = sorted(glob.glob(os.path.join(folder, "p*.jpg")))[start:start + count]
rows = (len(files) + cols - 1) // cols
sheet = Image.new("L", (cols * cell, rows * (cell + 18)), 255)
dr = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = Image.open(f)
    im.load()
    im = im.convert("L")
    im = ImageOps.autocontrast(im, cutoff=1)
    im.thumbnail((cell - 8, cell - 8), Image.LANCZOS)
    x = (i % cols) * cell
    y = (i // cols) * (cell + 18)
    sheet.paste(im, (x + 4, y + 16))
    dr.text((x + 6, y + 3), os.path.basename(f)[:34], fill=0)
sheet.save(out, quality=92)
print(out, sheet.size, "pages:", [os.path.basename(f) for f in files])
