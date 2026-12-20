import json, os, time, urllib.request

OUT = "scratch/_s22/invitals/anderson1919"
os.makedirs(OUT, exist_ok=True)
ROOT = "https://indianamemory.contentdm.oclc.org"
UA = "Mozilla/5.0 (research)"

pages = json.load(open("scratch/_s22/invitals/im_p1819coll6_91974_compound.json", encoding="utf-8"))["page"]

import sys
want = [int(x) for x in sys.argv[1:]] or list(range(1, 52))

for i in want:
    p = pages[i - 1]
    ptr = p["pageptr"]
    url = "%s/digital/api/singleitem/image/p1819coll6/%s/default.jpg?highlightTerms=&scale=100" % (ROOT, ptr)
    dest = os.path.join(OUT, "p%02d_%s.jpg" % (i, ptr))
    if os.path.exists(dest) and os.path.getsize(dest) > 20000:
        continue
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            b = r.read()
        open(dest, "wb").write(b)
        from PIL import Image
        im = Image.open(dest)
        print("p%02d ptr=%s  %d bytes  %s %s  %s" % (i, ptr, len(b), im.size, im.mode, url))
    except Exception as e:
        print("p%02d ptr=%s ERROR %r  %s" % (i, ptr, e, url))
    time.sleep(0.8)
