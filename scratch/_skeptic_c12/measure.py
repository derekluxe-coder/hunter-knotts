# Independent re-implementation of the stated metric. Not the builder's file.
from pathlib import Path
from PIL import Image
import statistics

ROOT = Path(r"C:\users\derek\hunter-knotts")
im = Image.open(ROOT/"scratch"/"rt33_cap_a.jpg").convert("L")
BOXES = {
 "cand_maynard": (950, 2640, 1615, 2750),
 "cand_modoc":   (745, 2730, 1150, 2825),
 "v2_maynard":   (1035, 2641, 1520, 2742),
 "v2_modoc":     (775, 2745, 1105, 2818),
}
def edges(img, band=6):
    px=list(img.getdata()); paper=statistics.median(px); thr=paper-60
    w,h=img.size
    f=lambda pts: round(sum(1 for p in pts if p<thr)/len(pts),4)
    return dict(paper=paper,
      top=f([img.getpixel((x,y)) for y in range(band) for x in range(w)]),
      bottom=f([img.getpixel((x,y)) for y in range(h-band,h) for x in range(w)]),
      left=f([img.getpixel((x,y)) for x in range(band) for y in range(h)]),
      right=f([img.getpixel((x,y)) for x in range(w-band,w) for y in range(h)]))
rows={}
for n,b in BOXES.items():
    c=im.crop(b); m=edges(c); rows[n]=m
    print(f"{n:14s} size={c.size} paper={m['paper']:5.1f}  top={m['top']*100:6.2f}%  bottom={m['bottom']*100:6.2f}%  left={m['left']*100:6.2f}%  right={m['right']*100:6.2f}%  MAX={max(m['top'],m['bottom'],m['left'],m['right'])*100:6.2f}%  SUM={(m['top']+m['bottom']+m['left']+m['right'])*100:6.2f}%")
print()
for key,lab in (("max","worst-edge"),("sum","total")):
    order=sorted(rows, key=lambda n: (max if key=="max" else sum)([rows[n]['top'],rows[n]['bottom'],rows[n]['left'],rows[n]['right']]))
    print(f"ranking by {lab}: {order}")
