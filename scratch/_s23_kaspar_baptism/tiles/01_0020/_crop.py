import sys, os
from PIL import Image
SRC = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\01_0020.jpg'
D = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\tiles\01_0020'
im = Image.open(SRC)

def crop(name, x0, y0, x1, y1, scale=2):
    c = im.crop((int(x0), int(y0), int(x1), int(y1)))
    c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS)
    p = os.path.join(D, name + '.png')
    c.save(p)
    print(name, c.size, p)

if __name__ == '__main__':
    name = sys.argv[1]
    x0, y0, x1, y1 = [float(v) for v in sys.argv[2:6]]
    scale = float(sys.argv[6]) if len(sys.argv) > 6 else 2
    crop(name, x0, y0, x1, y1, scale)
