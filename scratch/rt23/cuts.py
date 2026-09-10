"""RT0023 - candidate crops for the 1900 Pipe Creek sheet, placed off the
schedule's own row rules (pitch 51.7 px native, line 67 band starting 1757)
rather than by eye, then proved by eye before any reader sees them.

Controls are single relation/occupation words in the SAME enumerator's hand
that appear in NO target answer.  "Son" is deliberately NOT used as a control:
the answer being read in two of the targets is "Step-son", and rule 26a refuses
a control that pre-states part of the answer.
"""
import os

from PIL import Image, ImageDraw

SRC = "scratch/rt23/cen1900_pipecreek_leer.jpg"
OUT = "scratch/rt23"
im = Image.open(SRC)

BOXES = {
    "t_head":    (440, 1763, 1470, 1820),   # line 67  Leer, Charles M
    "t_wife":    (440, 1816, 1470, 1872),   # line 68  -, Mary J
    "t_joseph":  (440, 1966, 1470, 2022),   # line 71  Kilgore Joseph
    "t_elmer":   (440, 2018, 1470, 2073),   # line 72  -, Elmer
    "c_father":  (915, 2074, 1125, 2122),   # line 73  relation
    "c_daughter": (915, 928, 1160, 984),    # line 51  relation
    "c_baker":   (2620, 1288, 2900, 1346),  # line 58  occupation
}

for name, (x0, y0, x1, y1) in BOXES.items():
    c = im.crop((x0, y0, x1, y1))
    s = min(4.0, 1400.0 / max(1, c.width))
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c.save(os.path.join(OUT, name + ".jpg"), quality=95)
    print("%-12s native %4d,%4d,%4d,%-3d -> %dx%d" % (name, x0, y0, x1 - x0, y1 - y0, c.width, c.height))


def sheet(names, out, width=1400):
    ims = [Image.open(os.path.join(OUT, n + ".jpg")) for n in names]
    ims = [i.resize((width, int(i.height * width / i.width)), Image.LANCZOS) for i in ims]
    cv = Image.new("RGB", (width, sum(i.height + 26 for i in ims)), "white")
    d = ImageDraw.Draw(cv)
    y = 0
    for n, i in zip(names, ims):
        d.text((6, y + 6), n, fill="black")
        cv.paste(i, (0, y + 24))
        y += i.height + 26
    cv.save(out, quality=90)
    print("sheet", out, cv.size)


sheet(["t_head", "t_wife", "t_joseph", "t_elmer"], "out/_tmp/rt23_t.jpg")
sheet(["c_father", "c_daughter", "c_baker"], "out/_tmp/rt23_c.jpg")
