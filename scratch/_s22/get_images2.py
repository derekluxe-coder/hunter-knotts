import os, sys, re, time, json
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import BASE, HDRS, OUT

s = requests.Session()

TARGETS = [
    ("3007887", "b1853_William"),
    ("3007496", "b1854_LottW"),
    ("3007460", "b1854_SamuelF"),
    ("3013457", "b1858_MaryJ"),
    ("3006170", "b1861_Caroline"),
    ("3006345", "b1862_blank"),
    ("3006337", "b1862_David"),
    ("3001510", "b1863_Edwin"),
    ("3001501", "b1863_Ewell"),
    ("3001488", "b1863_George"),
    ("3001406", "b1863_Hettie"),
    ("3001986", "b1866_AndrewIStevens"),
    ("3003135", "b1868_Blanche"),
]

out = []
seen = {}
for rid, tag in TARGETS:
    vurl = BASE + "va_view.aspx?Id=%s&Type=Birth" % rid
    try:
        r = s.get(vurl, headers=HDRS, timeout=60)
    except Exception as e:
        print(rid, tag, "VIEW ERR", e); continue
    m = re.search(r'https?://images\.wvculture\.org/[^\s"\'<>]+', r.text, re.I)
    if not m:
        print(rid, tag, "NO IMAGE URL"); continue
    img = m.group(0)
    fn = "img_%s_%s.jpg" % (tag, rid)
    path = os.path.join(OUT, fn)
    if img in seen:
        print("%-22s %-9s %s  (same page as %s)" % (tag, rid, img, seen[img]))
        out.append({"id": rid, "tag": tag, "img": img, "file": seen[img], "dup": True})
        continue
    try:
        ri = s.get(img.replace("http://", "https://"), headers=HDRS, timeout=180)
        open(path, "wb").write(ri.content)
        st = "HTTP %d %d bytes" % (ri.status_code, len(ri.content))
    except Exception as e:
        st = "DL ERR %r" % e
    seen[img] = fn
    print("%-22s %-9s %s  %s" % (tag, rid, img, st))
    out.append({"id": rid, "tag": tag, "img": img, "file": fn, "status": st})
    time.sleep(1.0)

json.dump(out, open(os.path.join(OUT, "images2.json"), "w", encoding="utf-8"), indent=1)

from PIL import Image
Image.MAX_IMAGE_PIXELS = None
print("\n--- decode check ---")
for rec in out:
    if rec.get("dup"):
        continue
    p = os.path.join(OUT, rec["file"])
    try:
        im = Image.open(p); im.load()
        print("%-34s %s %s %d bytes" % (rec["file"], im.size, im.mode, os.path.getsize(p)))
    except Exception as e:
        print("%-34s DECODE FAIL %r" % (rec["file"], e))
