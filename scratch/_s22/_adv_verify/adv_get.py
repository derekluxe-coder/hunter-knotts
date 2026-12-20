import subprocess, os
from PIL import Image
out = r"C:\users\derek\hunter-knotts\scratch\_s22\_adv_verify"
base = "https://iiif.archive.org/iiif/jessaminecountyk17991826slsn$%d/full/full/0/default.jpg"
for n in (79, 39, 33):
    u = base % n
    f = os.path.join(out, "adv_leaf%d.jpg" % n)
    r = subprocess.run(["curl", "-s", "-L", "-o", f, "-w", "%{http_code}", u],
                       capture_output=True, text=True)
    code = r.stdout.strip()
    try:
        im = Image.open(f); im.load()
        print("leaf", n, "HTTP", code, "size", im.size, im.mode, "bytes", os.path.getsize(f))
    except Exception as e:
        print("leaf", n, "HTTP", code, "DECODE FAIL", e)
