import os, requests, urllib3
from PIL import Image
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess/ia_img"
os.makedirs(OUT, exist_ok=True)
IDENT = "jessaminecountyk17991826slsn"
SERVER = "ia801602.us.archive.org"
DIR = "/25/items/" + IDENT

for leaf in (18, 24, 32, 33):
    fn = "%s_%04d.jp2" % (IDENT, leaf + 1)
    url = ("https://%s/BookReader/BookReaderImages.php?zip=%s/%s_jp2.zip&file=%s_jp2/%s&scale=1&rotate=0"
           % (SERVER, DIR, IDENT, IDENT, fn))
    dest = os.path.join(OUT, "leaf%02d.jpg" % leaf)
    try:
        r = S.get(url, timeout=300)
        open(dest, "wb").write(r.content)
        im = Image.open(dest); im.load()
        print("OK leaf %2d  HTTP %s bytes=%8d size=%s mode=%s" % (leaf, r.status_code, len(r.content), im.size, im.mode))
        print("   ", url)
    except Exception as e:
        print("FAIL leaf %d %r  (HTTP %s, %d bytes)" % (leaf, e, getattr(r, 'status_code', '?'), len(getattr(r, 'content', b''))))
        print("   ", url)
