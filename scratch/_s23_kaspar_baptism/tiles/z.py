from PIL import Image
import os, sys
im = Image.open(r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\01_0026.jpg')
d = r'C:\users\derek\hunter-knotts\scratch\_s23_kaspar_baptism\tiles\01_0026'
def z(name, box, f=2):
    c = im.crop(box)
    c = c.resize((int(c.width*f), int(c.height*f)), Image.LANCZOS)
    p = os.path.join(d, name + '.png')
    c.save(p); print(p, c.size)

if __name__ == '__main__':
    import json
    for spec in json.loads(sys.argv[1]):
        z(spec[0], tuple(spec[1]), spec[2])
