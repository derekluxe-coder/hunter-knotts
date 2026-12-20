from PIL import Image, ImageOps, ImageFilter, ImageEnhance
import os, sys
SRC = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\01_0031.jpg'
D = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\tiles\01_0031\z'
os.makedirs(D, exist_ok=True)
def mk(name, x0,y0,x1,y1, scale=2.0):
    im = Image.open(SRC).convert('L')
    c = im.crop((x0,y0,x1,y1))
    c = ImageOps.autocontrast(c, cutoff=1)
    c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS)
    c = c.filter(ImageFilter.UnsharpMask(radius=3, percent=140, threshold=2))
    c = ImageEnhance.Contrast(c).enhance(1.35)
    p = os.path.join(D, name+'.png')
    c.save(p)
    print(p, c.size)
if __name__ == '__main__':
    a = sys.argv[1:]
    mk(a[0], int(a[1]),int(a[2]),int(a[3]),int(a[4]), float(a[5]) if len(a)>5 else 2.0)
