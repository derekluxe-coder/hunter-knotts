from pathlib import Path
from PIL import Image
import statistics
ROOT=Path(r"C:\users\derek\hunter-knotts")
im=Image.open(ROOT/"scratch"/"rt33_cap_a.jpg").convert("L")
L,T,R,B=775,2745,1105,2818
card=im.crop((L,T,R,B))
paper=statistics.median(list(card.getdata())); thr=paper-60
def frac(pts): return round(100*sum(1 for p in pts if p<thr)/len(pts),2)
print(f"paper tone {paper}  thr {thr}\n")
print("A) INK JUST OUTSIDE THE CUT (6px bands immediately beyond each edge):")
print("   above top   :", frac([im.getpixel((x,y)) for y in range(T-6,T) for x in range(L,R)]),"%")
print("   below bottom:", frac([im.getpixel((x,y)) for y in range(B,B+6) for x in range(L,R)]),"%")
print("   left of left:", frac([im.getpixel((x,y)) for x in range(L-6,L) for y in range(T,B)]),"%")
print("   right of rgt:", frac([im.getpixel((x,y)) for x in range(R,R+6) for y in range(T,B)]),"%")
print("\nB) BAND-OFFSET SWEEP on the TOP edge (the metric's stability):")
for off in range(0,19,2):
    print(f"   rows {off:2d}-{off+5:2d} inside top: {frac([im.getpixel((x,y)) for y in range(T+off,T+off+6) for x in range(L,R)]):6.2f}%")
print("\nC) BAND-OFFSET SWEEP on the RIGHT edge:")
for off in range(0,19,2):
    print(f"   cols {off:2d}-{off+5:2d} inside right: {frac([im.getpixel((x,y)) for x in range(R-off-6,R-off) for y in range(T,B)]):6.2f}%")
print("\nD) STROKE CONTINUITY: per-column ink in top row of cut vs rows just above")
topr=[1 for x in range(L,R) if im.getpixel((x,T))<thr]
abov=[1 for x in range(L,R) if im.getpixel((x,T-3))<thr]
print(f"   ink cols on the cut's very first row : {len(topr)} of {R-L}")
print(f"   ink cols 3px ABOVE the cut           : {len(abov)} of {R-L}  <- ink that was sliced away")
botr=[1 for x in range(L,R) if im.getpixel((x,B-1))<thr]
belo=[1 for x in range(L,R) if im.getpixel((x,B+2))<thr]
print(f"   ink cols on the cut's last row       : {len(botr)} of {R-L}")
print(f"   ink cols 3px BELOW the cut           : {len(belo)} of {R-L}  <- ink that was sliced away")
