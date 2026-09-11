"""Find every ink run (word) in a y-band and emit a CONTACT SHEET of the runs, each
tile labelled with its exact native box. Removes eyeballing from crop placement:
the label on the tile IS the region string to pass to the engine."""
import sys
import numpy as np
from PIL import Image, ImageDraw

src = sys.argv[1]; y0=int(sys.argv[2]); y1=int(sys.argv[3])
x0=int(sys.argv[4]); x1=int(sys.argv[5]); gap=int(sys.argv[6]); out=sys.argv[7]
pady = int(sys.argv[8]) if len(sys.argv)>8 else 0     # extra vertical pad on the cut
S    = int(sys.argv[9]) if len(sys.argv)>9 else 3

im = Image.open(src)
g = np.asarray(im.crop((x0,y0,x1,y1)).convert("L"), dtype=np.uint8)
col = (g < 140).mean(axis=0)
on = col > 0.015
runs, st = [], None
for i,v in enumerate(on):
    if v and st is None: st=i
    elif not v and st is not None: runs.append([st,i-1]); st=None
if st is not None: runs.append([st,len(on)-1])
merged=[]
for a,b in runs:
    if merged and a-merged[-1][1] <= gap: merged[-1][1]=b
    else: merged.append([a,b])
merged=[r for r in merged if r[1]-r[0] >= 12]

tiles=[]
for a,b in merged:
    nx0, nx1 = x0+a-6, x0+b+6
    c = im.crop((nx0, y0-pady, nx1, y1+pady))
    c = c.resize((c.size[0]*S, c.size[1]*S), Image.LANCZOS)
    tiles.append(("%d,%d,%d,%d" % (nx0, y0-pady, nx1-nx0, (y1+pady)-(y0-pady)), c))

W = max(t.size[0] for _,t in tiles)+20
H = sum(t.size[1]+30 for _,t in tiles)+20
sheet=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(sheet); y=10
for lab,t in tiles:
    d.text((10,y), lab, fill=(200,0,0)); y+=22
    sheet.paste(t,(10,y)); d.rectangle([10,y,10+t.size[0],y+t.size[1]], outline=(0,0,255)); y+=t.size[1]+8
sheet.save(out, quality=95)
print("WROTE %s  %d runs" % (out, len(tiles)))
for lab,_ in tiles: print("   ", lab)
