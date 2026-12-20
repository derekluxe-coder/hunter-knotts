"""Get the largest rendition the archive will serve for a given leaf.

Derek's standing rule: verify what you actually got, not what you asked for.
Every candidate is decoded and its real pixel count printed; the winner is
chosen on measured size, not on which URL looked most promising.
"""
import io
import os
import sys
import urllib.request
from PIL import Image

ITEM = "jessaminecountyk17991826slsn"
UA = {"User-Agent": "Mozilla/5.0"}
OUT = "scratch/_hw1810/leaves"
os.makedirs(OUT, exist_ok=True)


def variants(leaf):
    br = (f"https://ia801602.us.archive.org/BookReader/BookReaderImages.php"
          f"?id={ITEM}&itemPath=/25/items/{ITEM}"
          f"&server=ia801602.us.archive.org&page=n{leaf}")
    return [
        ("br_scale0", br + "&scale=0"),
        ("br_scale1", br + "&scale=1"),
        ("iiif_max", f"https://iiif.archive.org/iiif/{ITEM}%24{leaf}/full/max/0/default.jpg"),
        ("iiif_full", f"https://iiif.archive.org/iiif/{ITEM}%24{leaf}/full/full/0/default.jpg"),
        ("zip_jp2", f"https://archive.org/download/{ITEM}/{ITEM}_jp2.zip/{ITEM}_jp2%2F{ITEM}_{leaf:04d}.jp2"),
    ]


for leaf in [int(x) for x in sys.argv[1:]]:
    print(f"\n===== leaf {leaf} =====")
    best = (0, None, None)
    for name, url in variants(leaf):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = resp.read()
        except Exception as exc:
            print(f"  {name:10s} EXC {type(exc).__name__}: {str(exc)[:60]}")
            continue
        try:
            im = Image.open(io.BytesIO(data))
            px = im.size[0] * im.size[1]
            print(f"  {name:10s} {len(data):>9,}b  {im.size}  {round(px/1e6,2)} MP")
            if px > best[0]:
                best = (px, name, data)
        except Exception:
            print(f"  {name:10s} {len(data):>9,}b  NOT AN IMAGE")
    if best[1]:
        dst = f"{OUT}/leaf{leaf:03d}_best.jpg"
        Image.open(io.BytesIO(best[2])).convert("L").save(dst, quality=98)
        print(f"  WINNER {best[1]} -> {dst}  {round(best[0]/1e6,2)} MP")
