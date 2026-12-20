import hashlib, os
from PIL import Image

paths = [
    r"C:\users\derek\hunter-knotts\scratch\_s22\jess\img\seq179_69833.jpg",
    r"C:\users\derek\hunter-knotts\scratch\_s22\verify_jess\refetch_69833.jpg",
]
for p in paths:
    print("PATH:", p)
    print("  exists:", os.path.exists(p), "bytes:", os.path.getsize(p))
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    print("  sha256:", h)
    im = Image.open(p)
    im.load()
    print("  size:", im.size, "mode:", im.mode, "format:", im.format)
