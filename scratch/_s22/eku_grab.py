import os, re, json, requests, urllib3
from PIL import Image
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/eku"
os.makedirs(OUT, exist_ok=True)

def texts(o):
    d = {}
    for et in o.get("element_texts", []):
        d.setdefault(et["element"]["name"], []).append(et["text"])
    return d

TARGETS = {
    109504: "jesse_hunter_estate_1869",
    106585: "wb_hunter_affidavit_descent_1938",
}
for iid, tag in TARGETS.items():
    it = S.get("https://digitalcollections.eku.edu/api/items/%d" % iid, timeout=90).json()
    d = texts(it)
    print("=" * 76)
    print(tag, "item", iid)
    print(json.dumps({k: v for k, v in d.items()}, indent=1)[:900])
    fs = S.get("https://digitalcollections.eku.edu/api/files?item=%d" % iid, timeout=90).json()
    for n, f in enumerate(fs, 1):
        u = f["file_urls"]["original"]
        p = os.path.join(OUT, "%s_p%02d.jpg" % (tag, n))
        r = S.get(u, timeout=180)
        open(p, "wb").write(r.content)
        try:
            im = Image.open(p); im.load()
            print("   SAVED %s  HTTP %s  bytes=%d  size=%s mode=%s  <- %s"
                  % (p, r.status_code, len(r.content), im.size, im.mode, u))
        except Exception as e:
            print("   SAVED %s  BUT DECODE FAILED: %r" % (p, e))
