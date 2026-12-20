"""Install the three register pages into the canonical media store.

snap/main/ is the source tree publish.py copies FROM into both deploy trees
(publish.py line ~197). Writing into a deploy tree instead is the documented
2 Sep failure - a silently reverted edit. Thumbnails are 400 px wide to match
the house format.
"""
import hashlib
import os
import shutil
from PIL import Image

PAGES = [
    ("scratch/_hw1810/p304_page.jpg",
     "390_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p304_opening.jpg"),
    ("scratch/_hw1810/p305_page.jpg",
     "391_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p305_bequests.jpg"),
    ("scratch/_hw1810/p306_page.jpg",
     "392_1810_will_Henry_Hunter_Jessamine_KY_Will_Book_A_p306_heirs_signature_probate.jpg"),
]

MEDIA = "snap/main/media"
CAT = "snap/main/mediacat"
os.makedirs(MEDIA, exist_ok=True)
os.makedirs(CAT, exist_ok=True)

for src, name in PAGES:
    dst = os.path.join(MEDIA, name)
    if os.path.exists(dst):
        print("ALREADY PRESENT, not overwriting:", name)
        continue
    shutil.copy(src, dst)
    with Image.open(dst) as im:
        size = im.size
        t = im.copy()
        t.thumbnail((400, 4000), Image.LANCZOS)
        num = name.split("_", 1)[0]
        tpath = os.path.join(CAT, f"{num}_t.jpg")
        t.convert("RGB").save(tpath, quality=88)
    sha = hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]
    print(f"{name}\n   {size}  {os.path.getsize(dst):,}b  sha={sha}  thumb={t.size}")
