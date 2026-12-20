import os
from PIL import Image, ImageOps, ImageFilter
OUT = r'scratch/_s22/_adv_view'
P5 = r'scratch/_s22/garner_enoch_1812/p005_186445140.jpg'
im = Image.open(P5)
w, h = im.size
# very tight on the two handwritten digits after printed 18
box = (int(w*0.392), int(h*0.5985), int(w*0.442), int(h*0.6155))
c = im.crop(box)
print('native', c.size)
c = c.resize((c.size[0]*10, c.size[1]*10), Image.LANCZOS)
c = ImageOps.autocontrast(c.convert('L'))
c = c.filter(ImageFilter.UnsharpMask(radius=6, percent=180, threshold=2))
c.convert('RGB').save(os.path.join(OUT, 'd_year10x.jpg'), quality=97)
print('saved', c.size)

# the sworn-date 1876 at same magnification style for comparison
box2 = (int(w*0.47), int(h*0.9265), int(w*0.565), int(h*0.9435))
c2 = im.crop(box2)
print('native2', c2.size)
c2 = c2.resize((c2.size[0]*8, c2.size[1]*8), Image.LANCZOS)
c2 = ImageOps.autocontrast(c2.convert('L'))
c2 = c2.filter(ImageFilter.UnsharpMask(radius=6, percent=180, threshold=2))
c2.convert('RGB').save(os.path.join(OUT, 'd_1876_8x.jpg'), quality=97)
print('saved2', c2.size)
