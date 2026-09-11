"""Cut the exact crops the engine will build (pad 0) and lay them out as a labelled
contact sheet, so every box is proved by eye BEFORE dispatch."""
import sys
from PIL import Image, ImageDraw

SRC = "scratch/n11/mary_hunter_will_1857.jpg"
BOXES = {
 "c1 Witness":  (2975, 2120, 3220, 2200),
 "c2 Clerk":    (3690, 2492, 3875, 2565),
 "c3 certify":  (3478, 2582, 3675, 2655),
}
im = Image.open(SRC)
S = 3
tiles = []
for lab,(x0,y0,x1,y1) in BOXES.items():
    c = im.crop((x0,y0,x1,y1))
    c = c.resize((c.size[0]*S, c.size[1]*S), Image.LANCZOS)
    tiles.append((lab, c))
W = max(t.size[0] for _,t in tiles) + 20
H = sum(t.size[1]+34 for _,t in tiles) + 20
sheet = Image.new("RGB",(W,H),"white"); d = ImageDraw.Draw(sheet)
y = 10
for lab,t in tiles:
    d.text((10,y), lab, fill=(200,0,0)); y += 24
    sheet.paste(t,(10,y)); d.rectangle([10,y,10+t.size[0],y+t.size[1]], outline=(0,0,255))
    y += t.size[1]+10
sheet.save("scratch/n11/proof_controls.jpg", quality=95)
print("ok", sheet.size)
