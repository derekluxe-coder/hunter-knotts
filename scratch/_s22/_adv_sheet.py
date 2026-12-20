import sys, glob, os
from PIL import Image

files = sorted(glob.glob('scratch/_s22/bouse_adam_1812/*.jpg'))
start = int(sys.argv[1])
end = int(sys.argv[2])
out = sys.argv[3]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
cell = int(sys.argv[5]) if len(sys.argv) > 5 else 700

sel = files[start:end]
rows = (len(sel) + cols - 1) // cols
sheet = Image.new('L', (cols*cell, rows*cell), 255)
for i, f in enumerate(sel):
    im = Image.open(f).convert('L')
    im.thumbnail((cell-8, cell-8), Image.LANCZOS)
    x = (i % cols) * cell
    y = (i // cols) * cell
    sheet.paste(im, (x+4, y+4))
sheet.save(out, quality=92)
print(out, sheet.size, 'pages', start+1, 'to', start+len(sel))
for i, f in enumerate(sel):
    print('  cell', i+1, os.path.basename(f))
