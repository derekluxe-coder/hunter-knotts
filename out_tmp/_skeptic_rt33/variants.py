import json, cv2, numpy as np
from PIL import Image
SRC="scratch/rt33_cap_a.jpg"; PEN,ANY,REACH=110,175,70
BAND=(470,2080,1660,2610)
g=np.asarray(Image.open(SRC).convert("L")); pen=g<PEN; any_ink=g<ANY; H,W=g.shape
def clearance(own,x1,y1,x2,y2):
    f=any_ink&~own; o={}
    for name,rng,test in [("top",range(1,REACH+1),None)]: pass
    d=REACH
    for k in range(1,REACH+1):
        if y1-k<0: break
        if f[y1-k,x1:x2].any(): d=k-1; break
    o["top"]=d
    d=REACH
    for k in range(1,REACH+1):
        if y2+k>=H: break
        if f[y2+k,x1:x2].any(): d=k-1; break
    o["bottom"]=d
    d=REACH
    for k in range(1,REACH+1):
        if x1-k<0: break
        if f[y1:y2,x1-k].any(): d=k-1; break
    o["left"]=d
    d=REACH
    for k in range(1,REACH+1):
        if x2+k>=W: break
        if f[y1:y2,x2+k].any(): d=k-1; break
    o["right"]=d
    return o
def run(zones):
    recs=[]
    for zn,zx1,zy1,zx2,zy2 in zones:
        sub=pen[zy1:zy2,zx1:zx2].astype(np.uint8)
        d=cv2.dilate(sub,np.ones((5,21),np.uint8),1)
        n,lab,stats,_=cv2.connectedComponentsWithStats(d,connectivity=8)
        for i in range(1,n):
            x,y,w,h,a=stats[i]
            if not (120<=w<=620 and 38<=h<=170): continue
            osub=(lab==i)&(sub>0); ys,xs=np.nonzero(osub)
            if len(xs)<300: continue
            ax1,ax2=zx1+int(xs.min()),zx1+int(xs.max())+1
            ay1,ay2=zy1+int(ys.min()),zy1+int(ys.max())+1
            if not (ax2<BAND[0] or ax1>BAND[2] or ay2<BAND[1] or ay1>BAND[3]): continue
            of=np.zeros_like(pen); of[zy1:zy2,zx1:zx2]=osub
            cl=clearance(of,ax1,ay1,ax2,ay2)
            recs.append(dict(zone=zn,box=[ax1,ay1,ax2,ay2],min_clear=min(cl.values()),clearance=cl))
    recs.sort(key=lambda r:-r["min_clear"])
    return recs
VAR={
 "A: right y0-3260 + bottom y2830-3260 x0-3980": [("right",1700,0,3980,3260),("bottom",0,2830,3980,3260)],
 "B: right y300-3260 + bottom y2830-3260 x0-3980": [("right",1700,300,3980,3260),("bottom",0,2830,3980,3260)],
 "C: right y300-3271 + bottom y2830-3271 x0-3991": [("right",1700,300,3991,3271),("bottom",0,2830,3991,3271)],
 "D: right y0-3271 + bottom y2830-3271": [("right",1700,0,3991,3271),("bottom",0,2830,3991,3271)],
 "E: right y300-3260 + bottom y2830-3260 x0-1700": [("right",1700,300,3980,3260),("bottom",0,2830,1700,3260)],
}
for k,z in VAR.items():
    r=run(z); nz=[x for x in r if x["min_clear"]>0]
    print(f"{k}\n   total={len(r)} nonzero={len(nz)} -> {[(x['box'],x['min_clear']) for x in nz]}\n")

print("=== hunting for a geometry that yields 31 ===")
MORE={
 "F: right 1700-3991 y300-3271 + bottom 0-1700 y2830-3271":[("r",1700,300,3991,3271),("b",0,2830,1700,3271)],
 "G: right 1700-3980 y300-2830 + bottom 0-3980 y2830-3260":[("r",1700,300,3980,2830),("b",0,2830,3980,3260)],
 "H: right 1700-3980 y0-3271 + bottom 0-1700 y2830-3271":[("r",1700,0,3980,3271),("b",0,2830,1700,3271)],
 "I: right 1700-3980 y300-3260 only":[("r",1700,300,3980,3260)],
 "J: bottom 0-3980 y2830-3260 only":[("b",0,2830,3980,3260)],
 "K: right 1700-3980 y0-2830 + bottom 0-3980 y2830-3260":[("r",1700,0,3980,2830),("b",0,2830,3980,3260)],
}
for k,z in MORE.items():
    r=run(z); nz=[x for x in r if x["min_clear"]>0]
    print(f"{k}\n   total={len(r)} nonzero={len(nz)} tops={[(x['box'],x['min_clear']) for x in nz[:5]]}")
