from pathlib import Path
from PIL import Image
ROOT=Path(r"C:\users\derek\hunter-knotts")
im=Image.open(ROOT/"scratch"/"rt33_cap_a.jpg").convert("L")
L,R=775,1105; B=2818; thr=194
print("row profile (ink %% of the 330px width) around the cut's bottom edge y=2818:")
for y in range(2800,2840):
    n=sum(1 for x in range(L,R) if im.getpixel((x,y))<thr)
    mark=" <== CUT BOTTOM" if y==B else ("  [rule?]" if n>0.8*(R-L) else "")
    print(f"  y={y}  ink={100*n/(R-L):6.2f}%  {'#'*int(n/6)}{mark}")
