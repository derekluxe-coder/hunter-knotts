import os, sys, re, time, json
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import BASE, HDRS, OUT, save

s = requests.Session()

TARGETS = [
    # (id, Type, tag)
    ("3008375", "Birth", "b1855_LillaMay"),
    ("3012042", "Birth", "b1856_AlbertA"),
    ("3012101", "Birth", "b1856_Ernst"),
    ("3011992", "Birth", "b1856_LillaMay"),
    ("3013233", "Birth", "b1857_Charles"),
    ("3013457", "Birth", "b1858_MaryJ"),
    ("3006170", "Birth", "b1861_Caroline"),
    ("3006337", "Birth", "b1862_David"),
    ("3008701", "Birth", "b1855_Isaac"),
]

out = []
for rid, typ, tag in TARGETS:
    vurl = BASE + "va_view.aspx?Id=%s&Type=%s" % (rid, typ)
    try:
        r = s.get(vurl, headers=HDRS, timeout=60)
    except Exception as e:
        print(rid, "VIEW ERR", e); continue
    m = re.search(r'https?://images\.wvculture\.org/[^\s"\'<>]+', r.text, re.I)
    if not m:
        print(rid, tag, "NO IMAGE URL in viewer"); continue
    img = m.group(0)
    img_https = img.replace("http://", "https://")
    fn = "img_%s_%s.jpg" % (tag, rid)
    path = os.path.join(OUT, fn)
    try:
        ri = s.get(img_https, headers=HDRS, timeout=180)
        open(path, "wb").write(ri.content)
        st = "HTTP %d %d bytes" % (ri.status_code, len(ri.content))
    except Exception as e:
        st = "DL ERR %r" % e
    print("%-18s %-9s %s  %s" % (tag, rid, img, st))
    out.append({"id": rid, "tag": tag, "img": img, "file": fn, "status": st})
    time.sleep(1.0)

json.dump(out, open(os.path.join(OUT, "images.json"), "w", encoding="utf-8"), indent=1)

# verify decode
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
print("\n--- decode check ---")
for rec in out:
    p = os.path.join(OUT, rec["file"])
    try:
        im = Image.open(p); im.load()
        print("%-30s %s %s  %d bytes" % (rec["file"], im.size, im.mode, os.path.getsize(p)))
    except Exception as e:
        print("%-30s DECODE FAIL %r" % (rec["file"], e))
