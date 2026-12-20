import os, requests, urllib3
from PIL import Image
import numpy as np
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess/ia_img"
IDENT = "jessaminecountyk17991826slsn"

# correct offset: IIIF index = djvu OBJECT index + 1
for leaf in (19, 25, 33):
    dest = os.path.join(OUT, "L%02d.jpg" % leaf)
    if not os.path.exists(dest):
        u = "https://iiif.archive.org/iiif/%s$%d/full/full/0/default.jpg" % (IDENT, leaf)
        r = S.get(u, timeout=300)
        open(dest, "wb").write(r.content)
        print("fetched", u, r.status_code, len(r.content))
    im = Image.open(dest)
    a = np.asarray(im.convert("L"))
    print("L%02d size=%s mode=%s ink=%.4f" % (leaf, im.size, im.mode, float((a < 160).mean())))

# high-res crop of the HUNTER HENRY entry, bottom of leaf 33
im = Image.open(os.path.join(OUT, "L33.jpg"))
w, h = im.size
c = im.crop((int(w * 0.05), int(h * 0.845), int(w * 0.97), int(h * 0.95)))
c = c.resize((int(c.width * 2.6), int(c.height * 2.6)), Image.LANCZOS)
c.save(os.path.join(OUT, "L33_hunter_big.png"))
print("saved hunter crop", c.size)
