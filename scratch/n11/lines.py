"""Find text LINE bands by smoothed row-ink profile + valley split, in native y."""
import sys
import numpy as np
from PIL import Image
src=sys.argv[1]; x0=int(sys.argv[2]); x1=int(sys.argv[3]); y0=int(sys.argv[4]); y1=int(sys.argv[5])
im=Image.open(src).convert("L")
g=np.asarray(im.crop((x0,y0,x1,y1)),dtype=np.uint8)
ink=(g<140).mean(axis=1)
k=np.ones(7)/7.0
s=np.convolve(ink,k,mode="same")
thr=max(0.010, s.max()*0.16)
on=s>thr
runs,st=[],None
for i,v in enumerate(on):
    if v and st is None: st=i
    elif not v and st is not None: runs.append([st,i-1]); st=None
if st is not None: runs.append([st,len(on)-1])
runs=[r for r in runs if r[1]-r[0]>=14]
print("thr=%.4f  %d line bands in y=%d..%d" % (thr,len(runs),y0,y1))
for a,b in runs:
    print("  core y=%d..%d  h=%d" % (y0+a,y0+b,b-a+1))
