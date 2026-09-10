"""RT0021 - round 2 crops, corrected from the round-1 proof by eye.
Round 1 clipped the G of Gilbert, the E of Elmer and the leading loop of the
informant's given name; three of five candidate controls held a partial word.
All boxes below are native and were placed off the form's own horizontal rules
(y) and the dark-ink word extents (x).
"""
import os

from PIL import Image, ImageDraw

SRC = "scratch/rt21/elmer_dc1937.jpg"
OUT = "scratch/rt21"
im = Image.open(SRC)

BOXES = {
    # --- TARGETS ---
    "t2_fullname":   (620,  604, 1980,  706),
    "t2_birthplace": (660, 1420, 1440, 1504),
    "t2_fathername": (580, 1488, 1420, 1584),
    "t2_fatherbp":   (660, 1556, 1440, 1646),
    "t2_mothermaid": (640, 1626, 1420, 1716),
    "t2_motherbp":   (660, 1694, 1440, 1792),
    "t2_informant":  (595, 1776, 1500, 1872),
    "t2_spouse":     (620,  955, 1400, 1060),
    "t2_age":        (376, 1085, 1420, 1190),
    "t2_deathdate":  (1500, 830, 2450,  950),
    "t2_burial":     (376, 1950, 1440, 2062),
    "t2_undertaker": (376, 2040, 1440, 2130),
    # --- CONTROLS (each must hold ONE complete word with white margin) ---
    "c2_male":       (395,  862,  650,  952),
    "c2_white":      (698,  862,  958,  952),
    "c2_married":    (992,  862, 1382,  958),
    "c2_farmer":     (915, 1172, 1335, 1262),
}

for name, (x0, y0, x1, y1) in BOXES.items():
    c = im.crop((x0, y0, x1, y1))
    s = min(4.0, 1400.0 / max(1, c.width))
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c.save(os.path.join(OUT, name + ".jpg"), quality=95)
    print("%-15s native %4d,%4d,%4d,%-4d -> %dx%d"
          % (name, x0, y0, x1 - x0, y1 - y0, c.width, c.height))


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


sheet(["c2_male", "c2_white", "c2_married", "c2_farmer"], "out/_tmp/rt21_c2.jpg")
sheet(["t2_fullname", "t2_fathername", "t2_mothermaid", "t2_informant"],
      "out/_tmp/rt21_t2a.jpg")
sheet(["t2_spouse", "t2_age", "t2_deathdate", "t2_burial", "t2_undertaker"],
      "out/_tmp/rt21_t2b.jpg")
