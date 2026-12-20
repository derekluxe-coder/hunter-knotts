import os, requests, urllib3
from PIL import Image
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess/ia_img"
os.makedirs(OUT, exist_ok=True)
IDENT = "jessaminecountyk17991826slsn"

def grab(url, dest):
    try:
        r = S.get(url, timeout=300, allow_redirects=True)
        if r.status_code != 200 or len(r.content) < 3000:
            return "HTTP %s len %d" % (r.status_code, len(r.content))
        open(dest, "wb").write(r.content)
        im = Image.open(dest); im.load()
        return "OK bytes=%d size=%s mode=%s" % (len(r.content), im.size, im.mode)
    except Exception as e:
        return "ERR %r" % (e,)

for leaf in (18, 24, 32, 33):
    cands = [
        ("iiif", "https://iiif.archive.org/iiif/%s$%d/full/full/0/default.jpg" % (IDENT, leaf)),
        ("iiif2", "https://iiif.archive.org/image/iiif/%s$%d/full/full/0/default.jpg" % (IDENT, leaf)),
        ("dl", "https://archive.org/download/%s/page/n%d.jpg" % (IDENT, leaf)),
    ]
    for tag, u in cands:
        dest = os.path.join(OUT, "leaf%02d_%s.jpg" % (leaf, tag))
        res = grab(u, dest)
        print("leaf %2d %-6s %s" % (leaf, tag, res))
        print("        ", u)
        if res.startswith("OK"):
            break
