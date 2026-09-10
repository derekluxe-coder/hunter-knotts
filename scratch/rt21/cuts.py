"""RT0021 - cut candidate TARGET and CONTROL crops from measured native
coordinates and lay them out on contact sheets for the orchestrator to prove by
eye before any reader sees them (the RT0020 lesson: place boxes from measurement,
prove single-word controls by eye, then run with --pad 0).
"""
import os

from PIL import Image, ImageDraw

SRC = "scratch/rt21/elmer_dc1937.jpg"
OUT = "scratch/rt21"
im = Image.open(SRC)

# name -> (x0, y0, x1, y1)  NATIVE, from the form's own horizontal rules
BOXES = {
    # --- candidate TARGETS ---
    "t_fullname":   (700,  596, 1960,  722),
    "t_birthplace": (700, 1424, 1480, 1500),
    "t_fathername": (690, 1492, 1480, 1578),
    "t_fatherbp":   (700, 1558, 1480, 1640),
    "t_mothermaid": (690, 1630, 1480, 1712),
    "t_motherbp":   (700, 1696, 1480, 1780),
    "t_informant":  (660, 1778, 1520, 1852),
    "t_infaddr":    (660, 1840, 1480, 1918),
    "t_age":        (376, 1090, 1410, 1180),
    "t_occupation": (860, 1170, 1410, 1260),
    "t_particulars":(376,  860, 1410,  980),
    "t_burial":     (376, 1955, 1420, 2060),
    # --- candidate CONTROLS (must each hold ONE complete word, white margin) ---
    "c_farmer":     (940, 1176, 1330, 1258),
    "c_alexandria": (690, 1846, 1180, 1918),
    "c_white":      (640,  856,  900,  935),
    "c_married":    (960,  856, 1370,  940),
    "c_male":       (400,  856,  650,  940),
}

for name, (x0, y0, x1, y1) in BOXES.items():
    c = im.crop((x0, y0, x1, y1))
    s = min(4.0, 1400.0 / max(1, c.width))
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c.save(os.path.join(OUT, name + ".jpg"), quality=95)
    print("%-15s native %4d,%4d %4dx%-4d -> %dx%d (x%.2f)"
          % (name, x0, y0, x1 - x0, y1 - y0, c.width, c.height, s))

# contact sheets: stack in two groups so each is readable in one look
def sheet(names, out, width=1400):
    ims = [Image.open(os.path.join(OUT, n + ".jpg")) for n in names]
    ims = [i.resize((width, int(i.height * width / i.width)), Image.LANCZOS) for i in ims]
    H = sum(i.height + 26 for i in ims)
    cv = Image.new("RGB", (width, H), "white")
    d = ImageDraw.Draw(cv)
    y = 0
    for n, i in zip(names, ims):
        d.text((6, y + 6), n, fill="black")
        cv.paste(i, (0, y + 24))
        y += i.height + 26
    cv.save(out, quality=90)
    print("sheet", out, cv.size)

sheet(["t_fullname", "t_birthplace", "t_fathername", "t_fatherbp",
       "t_mothermaid", "t_motherbp"], "out/_tmp/rt21_sheet_a.jpg")
sheet(["t_informant", "t_infaddr", "t_age", "t_occupation", "t_particulars"],
      "out/_tmp/rt21_sheet_b.jpg")
sheet(["c_farmer", "c_alexandria", "c_white", "c_married", "c_male"],
      "out/_tmp/rt21_sheet_c.jpg")
