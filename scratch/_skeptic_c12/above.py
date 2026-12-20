from pathlib import Path
from PIL import Image
ROOT=Path(r"C:\users\derek\hunter-knotts")
im=Image.open(ROOT/"scratch"/"rt33_cap_a.jpg").convert("L")
L,R=775,1105; thr=194
def runs(y):
    cols=[x for x in range(L,R) if im.getpixel((x,y))<thr]
    out=[];s=None;p=None
    for x in cols:
        if s is None: s=x
        elif x!=p+1: out.append((s,p)); s=x
        p=x
    if s is not None: out.append((s,p))
    return out
for y in (2738,2741,2744,2745,2746,2748):
    print(f"y={y}{'  <== CUT TOP' if y==2745 else ''}: runs {runs(y)}")
sl=im.crop((L,2725,R,2760)); sl=sl.resize((sl.width*4,sl.height*4),Image.LANCZOS)
sl.save(ROOT/"scratch"/"_skeptic_c12"/"above_cut.png"); print("saved above_cut.png (y2725-2760; cut top at 2745)")
