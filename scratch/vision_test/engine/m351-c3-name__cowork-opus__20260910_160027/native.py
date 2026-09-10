import os, sys
from PIL import Image, ImageFilter

D = r"C:\Users\derek\hunter-knotts\scratch\vision_test\engine\m351-c3-name__cowork-opus__20260910_160027"

def flatten(im, bgr):
    bg = im.filter(ImageFilter.GaussianBlur(radius=bgr))
    px = im.load(); bx = bg.load(); w,h = im.size
    out = Image.new("L",(w,h)); op = out.load()
    for y in range(h):
        for x in range(w):
            b = bx[x,y] or 1
            v = int(px[x,y]*255.0/b)
            op[x,y] = 255 if v>255 else v
    return out

def gam(im,g):
    return im.point([max(0,min(255,int(255.0*((i/255.0)**g)))) for i in range(256)])

name,l,t,r,b,out = sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
src = Image.open(os.path.join(D,name+".jpg")).convert("L")
W,H = src.size
# go to native: the crops carry no detail below ~4px, so /4 is lossless
nat = src.resize((W//4, H//4), Image.LANCZOS)
nw,nh = nat.size
cr = nat.crop((int(l*nw),int(t*nh),int(r*nw),int(b*nh)))
cw,ch = cr.size
f = gam(flatten(cr, 4), 2.4)
s = max(1, min(2000//cw, 900//ch))
panels = [
    ("nearest", f.resize((cw*s,ch*s), Image.NEAREST)),
    ("smooth",  f.resize((cw*s,ch*s), Image.LANCZOS)),
]
sheet = Image.new("L",(cw*s, (ch*s)*2+10), 255)
for i,(_,p) in enumerate(panels):
    sheet.paste(p,(0,i*(ch*s+10)))
sheet.save(os.path.join(D,out+".png"))
print(out, "native crop", (cw,ch), "scale", s, sheet.size)
