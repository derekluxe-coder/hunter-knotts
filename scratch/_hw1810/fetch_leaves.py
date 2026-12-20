"""Fetch a span of leaves at the largest resolution the archive serves.

The endpoint was chosen by measurement in probe.py: BookReaderImages returns
7.22 MP where the IIIF endpoint returns 5.16 MP and the copy the project already
holds is 1.17 MP.
"""
import os
import sys
import time
import urllib.request
from PIL import Image

ITEM = "jessaminecountyk17991826slsn"
BASE = ("https://ia801602.us.archive.org/BookReader/BookReaderImages.php"
        f"?id={ITEM}&itemPath=/25/items/{ITEM}"
        "&server=ia801602.us.archive.org&page=n{n}&scale=1")
OUT = "scratch/_hw1810/leaves"
os.makedirs(OUT, exist_ok=True)

lo, hi = int(sys.argv[1]), int(sys.argv[2])
for n in range(lo, hi + 1):
    dst = f"{OUT}/n{n:03d}.jpg"
    if not (os.path.exists(dst) and os.path.getsize(dst) > 20000):
        req = urllib.request.Request(BASE.format(n=n),
                                     headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                open(dst, "wb").write(resp.read())
        except Exception as exc:
            print(f"n{n:<4d} FAILED {type(exc).__name__}: {str(exc)[:70]}")
            continue
        time.sleep(1.2)
    with Image.open(dst) as im:
        size = im.size
    print(f"n{n:<4d} {size}  {round(size[0]*size[1]/1e6,2)} MP  "
          f"{os.path.getsize(dst):,}b")
