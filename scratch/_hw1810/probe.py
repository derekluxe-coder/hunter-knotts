"""Test which Internet Archive image endpoint actually serves this item's pages.

Verify by capability, not by documentation: an endpoint counts as working only
when the bytes it returns decode as an image of plausible size.
"""
import io
import urllib.request
from PIL import Image

ITEM = "jessaminecountyk17991826slsn"
LEAF = 16
UA = {"User-Agent": "Mozilla/5.0"}

CANDIDATES = [
    ("iiif-v2", f"https://iiif.archive.org/iiif/{ITEM}%24{LEAF}/full/full/0/default.jpg"),
    ("iiif-v3", f"https://iiif.archive.org/iiif/3/{ITEM}%24{LEAF}/full/max/0/default.jpg"),
    ("zip-direct", f"https://archive.org/download/{ITEM}/{ITEM}_jp2.zip/{ITEM}_jp2%2F{ITEM}_{LEAF:04d}.jp2"),
    ("brimages", f"https://ia801602.us.archive.org/BookReader/BookReaderImages.php?id={ITEM}&itemPath=/25/items/{ITEM}&server=ia801602.us.archive.org&page=n{LEAF}&scale=1"),
]

for name, url in CANDIDATES:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
            code = resp.status
    except Exception as exc:
        print(f"{name:12s} EXC  {type(exc).__name__}: {str(exc)[:90]}")
        continue
    head = data[:60]
    try:
        im = Image.open(io.BytesIO(data))
        print(f"{name:12s} HTTP {code}  {len(data):,}b  DECODES {im.size} {im.mode} "
              f"{round(im.size[0]*im.size[1]/1e6,2)} MP")
        open(f"scratch/_hw1810/probe_{name}.jpg", "wb").write(data)
    except Exception as exc:
        print(f"{name:12s} HTTP {code}  {len(data):,}b  NOT AN IMAGE: {head[:50]!r}")
