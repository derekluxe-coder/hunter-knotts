import json, os, time, urllib.request
from PIL import Image

OUT = "scratch/_s22/invitals/anderson1919"
os.makedirs(OUT, exist_ok=True)
ROOT = "https://indianamemory.contentdm.oclc.org"
UA = "Mozilla/5.0 (research)"
pages = json.load(open("scratch/_s22/invitals/im_p1819coll6_91974_compound.json", encoding="utf-8"))["page"]

paths = []
for i, p in enumerate(pages, 1):
    ptr = p["pageptr"]
    dest = os.path.join(OUT, "sm_%02d_%s.jpg" % (i, ptr))
    if not (os.path.exists(dest) and os.path.getsize(dest) > 5000):
        url = "%s/iiif/2/p1819coll6:%s/full/900,/0/default.jpg" % (ROOT, ptr)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                open(dest, "wb").write(r.read())
            time.sleep(0.5)
        except Exception as e:
            print("p%02d ERROR %r" % (i, e)); continue
    paths.append((i, dest))

print("downloaded:", len(paths))
COLS, ROWS = 4, 3
TW, TH = 700, 690
per = COLS * ROWS
for s in range(0, len(paths), per):
    chunk = paths[s:s + per]
    sheet = Image.new("RGB", (COLS * TW, ROWS * TH), "white")
    for k, (i, pth) in enumerate(chunk):
        try:
            im = Image.open(pth).convert("RGB")
        except Exception:
            continue
        im.thumbnail((TW - 8, TH - 8))
        sheet.paste(im, ((k % COLS) * TW + 4, (k // COLS) * TH + 4))
    o = os.path.join(OUT, "sheet_%02d_%02d.jpg" % (chunk[0][0], chunk[-1][0]))
    sheet.save(o, quality=88)
    print("sheet:", o, sheet.size, "leaves", chunk[0][0], "-", chunk[-1][0])
