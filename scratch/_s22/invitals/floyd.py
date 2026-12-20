import html, json, os, re, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"


def probe(url, save=None, n=3500, show_links=False):
    print("=" * 100)
    print("URL: " + url)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            code = r.getcode()
            final = r.geturl()
            t = r.read().decode("utf-8", "replace")
    except Exception as e:
        print("   -> ERROR %r" % (e,))
        return None
    print("   -> %s  %d bytes  final=%s" % (code, len(t), final))
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(t)
    b = re.sub(r"(?is)<(script|style|nav|footer|head)[^>]*>.*?</\1>", " ", t)
    x = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", b))
    x = re.sub(r"[ \t]+", " ", x); x = re.sub(r"\n\s*\n+", "\n", x)
    print(x[:n])
    if show_links:
        ls = sorted(set(re.findall(r'href="([^"]+)"', t)))
        rel = [l for l in ls if any(k in l.lower() for k in
               ["death", "birth", "marriage", "vital", "genealog", "index", "record", "health", "indiana-room", "local-history"])]
        print("   --- RELEVANT LINKS ---")
        for l in rel[:35]:
            print("      " + l)
    return t


for u, s in [
    ("https://www.floydcounty.in.gov/health-department", "floyd_health.html"),
    ("https://www.nafclibrary.org/", "nafc_home.html"),
    ("https://www.ingenweb.org/infloyd/", "ingenweb_floyd.html"),
]:
    probe(u, s, show_links=True)
    time.sleep(1.5)
