"""Download a span of leaves at FULL resolution and identify them by content.

Which printed page maps to which scan leaf is unknown (the item's page-number
map is empty), so the leaf is found by reading the pages rather than by assuming
an offset - rule 10b: never guess where to look when a determinate route exists.
"""
import subprocess
import sys
import os
from PIL import Image

ITEM = "jessaminecountyk17991826slsn"
BASE = ("https://ia801602.us.archive.org/BookReader/BookReaderImages.php"
        f"?zip=/25/items/{ITEM}/{ITEM}_jp2.zip&file={ITEM}_jp2/{ITEM}_")
OUT = "scratch/_hw1810/leaves"
os.makedirs(OUT, exist_ok=True)

lo, hi = int(sys.argv[1]), int(sys.argv[2])
for n in range(lo, hi + 1):
    dst = f"{OUT}/leaf_{n:04d}.jpg"
    if os.path.exists(dst) and os.path.getsize(dst) > 5000:
        pass
    else:
        url = f"{BASE}{n:04d}.jp2&scale=1&rotate=0"
        subprocess.run(["curl", "-sL", "--max-time", "120", url, "-o", dst],
                       check=False)
    try:
        with Image.open(dst) as im:
            size = im.size
    except Exception as exc:
        print(f"leaf {n:4d}  FAILED  {exc}")
        continue
    mp = round(size[0] * size[1] / 1e6, 2)
    print(f"leaf {n:4d}  {size}  {mp} MP  {os.path.getsize(dst):,}b")
