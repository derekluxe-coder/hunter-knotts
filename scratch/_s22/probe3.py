import os, re, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

def get(tag, url, maxlen=1500, save=True):
    try:
        r = S.get(url, timeout=150)
        print("=" * 72)
        print(tag, "HTTP", r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("url:", url)
        if save:
            open(os.path.join(OUT, "p3_%s.txt" % tag), "w", encoding="utf-8", errors="replace").write(r.text)
        t = r.text
        if "Making sure you" in t:
            print("   >>> ANUBIS BOT WALL")
            return r
        print(t[:maxlen])
        return r
    except Exception as e:
        print("=" * 72); print(tag, "ERROR", repr(e)[:220]); return None

for ident in ("xt7sbc3svc4k", "xt7rn872vw8p"):
    get("mets_" + ident, "https://exploreuk.uky.edu/dips/%s/data/mets.xml" % ident, 2500)

# rootsweb books page via plain curl-equivalent
get("rootsweb_books", "https://sites.rootsweb.com/~kyjessam/misc/Books.html", 4000)
