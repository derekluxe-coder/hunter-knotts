import re
import urllib.request
from PIL import Image

url = 'https://iiif.archive.org/iiif/kentuckyrecordse0001arde%24128/full/full/0/default.jpg'
out = 'scratch/_s22/_adv_ky_leaf128.jpg'
with urllib.request.urlopen(url) as r:
    print('HTTP', r.status, r.headers.get('Content-Type'))
    open(out, 'wb').write(r.read())

im = Image.open(out)
print('REAL DIMENSIONS:', im.size, im.mode)
im.load()

src = open('scratch/_s22/_adv_ky.xml', encoding='utf-8', errors='replace').read()
objs = re.split(r'(?=<OBJECT )', src)
o = objs[128]
for m in re.finditer(r'<WORD coords="([^"]+)"[^>]*>([^<]*)</WORD>', o):
    if 'Renfrow' in m.group(2) or '(124)' in m.group(2):
        print('TOKEN', repr(m.group(2)), 'coords', m.group(1))
