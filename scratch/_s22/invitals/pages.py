import html, os, re, sys, time, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
H = {"User-Agent": "Mozilla/5.0 (research)"}


def text_of(url, save):
    try:
        req = urllib.request.Request(url, headers=H)
        with urllib.request.urlopen(req, timeout=90) as r:
            code = r.getcode()
            t = r.read().decode("utf-8", "replace")
    except Exception as e:
        return None, repr(e), None
    open(os.path.join(OUT, save), "w", encoding="utf-8").write(t)
    body = re.sub(r"(?is)<(script|style|nav|footer|head)[^>]*>.*?</\1>", " ", t)
    txt = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", body))
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    return code, txt, t


URLS = [
    ("https://www.in.gov/health/vital-records/", "idoh_vital.html"),
    ("https://www.in.gov/library/genealogy/", "isl_genealogy.html"),
    ("https://www.in.gov/iara/services-for-public/search-archives-holdings/", "iara_holdings.html"),
]

for u, s in URLS:
    code, txt, raw = text_of(u, s)
    print("=" * 100)
    print("URL: %s  -> %s" % (u, code))
    if txt is None or code is None:
        print("ERROR:", txt)
        continue
    print(txt[:5000])
    print()
    if raw:
        links = sorted(set(re.findall(r'href="([^"]+)"', raw)))
        rel = [l for l in links if any(k in l.lower() for k in
               ["death", "birth", "marriage", "vital", "genealog", "index", "digital", "search"])]
        print("--- RELEVANT LINKS ---")
        for l in rel[:40]:
            print("   " + l)
    time.sleep(1)
