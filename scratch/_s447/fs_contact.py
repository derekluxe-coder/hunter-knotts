"""Fetch small versions of chosen images on a film and tile them into one labelled contact sheet.
usage: fs_contact.py <film_json> <outdir> <level> <i> [<i> ...]"""
import sys, json, subprocess, os, time
from PIL import Image, ImageDraw
fj, outdir, level = sys.argv[1], sys.argv[2], sys.argv[3]
idx = [int(x) for x in sys.argv[4:]]
arks = json.load(open(fj))["arks"]
os.makedirs(outdir, exist_ok=True)
thumbs = []
for i in idx:
    p = os.path.join(outdir, "c%04d.jpg" % i)
    if not os.path.exists(p):
        subprocess.run([r"tools\venv\Scripts\python.exe", "scratch/rt26/fs_tiles.py", arks[i - 1], p, "--level", level],
                       capture_output=True, text=True)
        time.sleep(1.5)
    try:
        im = Image.open(p).convert("RGB"); im.thumbnail((560, 440)); thumbs.append((i, im))
    except Exception as e:
        print("fail", i, e)
cols = 4; W, H = 570, 470
sheet = Image.new("RGB", (cols * W, ((len(thumbs) + cols - 1) // cols) * H), "white")
d = ImageDraw.Draw(sheet)
for k, (i, im) in enumerate(thumbs):
    x, y = (k % cols) * W, (k // cols) * H
    sheet.paste(im, (x + 5, y + 25)); d.text((x + 8, y + 5), "image %d" % i, fill="red")
out = os.path.join(outdir, "sheet_%s.jpg" % "_".join(map(str, idx[:1] + idx[-1:])))
sheet.save(out, quality=85); print(out, len(thumbs))
