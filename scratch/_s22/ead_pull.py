import os, re, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

jobs = [
    ("xt7sbc3svc4k", "67m67.xml"),
    ("xt7sbc3svc4k", "67m67.dao.xml"),
    ("xt7rn872vw8p", "58m46.xml"),
    ("xt7rn872vw8p", "58m46.dao.xml"),
]
for ident, fn in jobs:
    u = "https://exploreuk.uky.edu/dips/%s/data/%s" % (ident, fn)
    dest = os.path.join(OUT, "ead_%s" % fn)
    try:
        r = S.get(u, timeout=240)
        open(dest, "wb").write(r.content)
        print("%-16s HTTP %s len %8d -> %s" % (fn, r.status_code, len(r.content), dest))
    except Exception as e:
        print(fn, "ERR", repr(e)[:150])
