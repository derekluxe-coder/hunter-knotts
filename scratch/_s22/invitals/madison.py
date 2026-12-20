import html, os, re, time, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"


def probe(url, save=None, n=2200):
    print("=" * 96)
    print("URL: " + url)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=45) as r:
            code, final = r.getcode(), r.geturl()
            t = r.read().decode("utf-8", "replace")
    except Exception as e:
        print("   -> ERROR %r" % (e,)); return None
    print("   -> %s  %d bytes  final=%s" % (code, len(t), final))
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(t)
    b = re.sub(r"(?is)<(script|style|nav|footer|head)[^>]*>.*?</\1>", " ", t)
    x = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", b))
    x = re.sub(r"[ \t]+", " ", x); x = re.sub(r"\n\s*\n+", "\n", x)
    print(x[:n])
    ls = sorted(set(re.findall(r'href="([^"]+)"', t)))
    rel = [l for l in ls if any(k in l.lower() for k in
           ["death", "obit", "genealog", "index", "cemetery", "local-history", "history"])]
    if rel:
        print("   --- RELEVANT LINKS ---")
        for l in rel[:25]:
            print("      " + l)
    return t


for u, s in [
    ("https://www.and.lib.in.us/", "apl_home.html"),
    ("https://www.tiptonlibrary.org/", "tipton_lib.html"),
    ("https://www.kokomolibrary.org/genealogy", "howard_lib.html"),
    ("https://www.winchester.lib.in.us/", "randolph_lib.html"),
]:
    probe(u, s)
    time.sleep(1.2)
