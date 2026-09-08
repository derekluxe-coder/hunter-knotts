"""Cut a native-pixel region and save an upscaled preview. Usage:
   python3 cut.py <src> <name> x,y,w,h [scale]"""
import sys, os
from PIL import Image
src, name, region = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(",")]
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
im = Image.open(src); W, H = im.size
x, y, w, h = region
x, y = max(0, x), max(0, y); w, h = min(w, W - x), min(h, H - y)
c = im.crop((x, y, x + w, y + h))
c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
out = os.path.join("scratch/n5/thumbs", name + ".jpg")
c.convert("RGB").save(out, quality=88, optimize=True)
print(f"{name}  src={W}x{H}  region={x},{y},{w},{h}  out={c.width}x{c.height}  {os.path.getsize(out)//1024}KB")
