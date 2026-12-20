import os, re, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

def get(tag, url, params=None, maxlen=1500):
    try:
        r = S.get(url, params=params, timeout=150)
        print("=" * 72)
        print(tag, "HTTP", r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("url:", r.url)
        open(os.path.join(OUT, "k2_%s.txt" % tag), "w", encoding="utf-8", errors="replace").write(r.text)
        t = r.text
        if "json" in (r.headers.get("content-type") or ""):
            print(t[:maxlen]); return r
        s = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
        s = re.sub(r"(?s)<[^>]+>", " ", s)
        print(" ".join(s.split())[:maxlen])
        return r
    except Exception as e:
        print("=" * 72); print(tag, "ERROR", repr(e)[:220]); return None

get("judicial_home", "https://judicialindexes.ky.gov/")
get("preservica", "https://kdla.access.preservica.com/portal/")
get("worldcat", "https://kdla.on.worldcat.org/discovery")
