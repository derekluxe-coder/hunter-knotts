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
for y in (2817,2820,2822,2829):
    r=runs(y)
    print(f"y={y}: {len(r)} ink runs -> {r if len(r)<12 else str(r[:12])+' ...'}")
# crop showing ONLY the sliver between the cut and the rule
sl=im.crop((L,2810,R,2834)); sl=sl.resize((sl.width*4,sl.height*4),Image.LANCZOS)
sl.save(ROOT/"scratch"/"_skeptic_c12"/"below_cut.png"); print("saved below_cut.png (y2810-2834; cut at 2818, rule ~2829)")
