from PIL import Image
import sys

src = "scratch/_s22/inobits/hutson_palladium_19060416_p8.jpg"
im = Image.open(src)
W, H = im.size
print("source", im.size, im.mode)
# The story sits about a quarter of the way through the page text; sweep columns 1-3.
for i, (x0, x1) in enumerate([(0, 520), (460, 980), (920, 1440), (1380, 1900)], start=1):
    c = im.crop((x0, 0, x1, H))
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    out = "scratch/_s22/inobits/_col%d.png" % i
    c.save(out)
    print(out, c.size)
