import os, sys
from PIL import Image, ImageOps, ImageFilter
D = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\tiles\01_0017'
SRC = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\01_0017.jpg'
im = Image.open(SRC)

def z(name, box, s):
    c = im.crop(box)
    c = c.filter(ImageFilter.UnsharpMask(radius=2, percent=160, threshold=2))
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c = ImageOps.autocontrast(c, cutoff=2)
    p = os.path.join(D, name + '.png')
    c.save(p)
    print(name, c.size)

if __name__ == '__main__':
    args = sys.argv[1:]
    while args:
        name, x0, y0, x1, y1, s = args[:6]
        args = args[6:]
        z(name, (int(x0), int(y0), int(x1), int(y1)), float(s))
