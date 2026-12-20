import os, json, requests, urllib3
from PIL import Image
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
ID = "xt74xg9f598g"
BASE = "https://exploreuk.uky.edu/dips/%s/data/" % ID
OUT = "scratch/_s22/jess/img"
os.makedirs(OUT, exist_ok=True)
pages = json.load(open("scratch/_s22/jess/pages.json"))
want = {176, 177, 178, 179, 180, 181}
for p in pages:
    if p["order"] not in want or not p["ref"]:
        continue
    dest = os.path.join(OUT, "seq%03d_%s" % (p["order"], os.path.basename(p["ref"])))
    r = S.get(BASE + p["ref"], timeout=180)
    open(dest, "wb").write(r.content)
    try:
        im = Image.open(dest); im.load()
        print("OK  %-44s HTTP %s bytes=%7d size=%s mode=%s" % (dest, r.status_code, len(r.content), im.size, im.mode))
    except Exception as e:
        print("DECODE FAIL %s %r" % (dest, e))
    print("    url:", BASE + p["ref"])
