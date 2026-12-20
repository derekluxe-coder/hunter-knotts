import html, os, re, time, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
H = {"User-Agent": "Mozilla/5.0 (research)"}


def show(url, save, n=7000):
    try:
        req = urllib.request.Request(url, headers=H)
        with urllib.request.urlopen(req, timeout=90) as r:
            code = r.getcode(); t = r.read().decode("utf-8", "replace")
    except Exception as e:
        print("=" * 100); print("URL: %s -> ERROR %r" % (url, e)); return
    open(os.path.join(OUT, save), "w", encoding="utf-8").write(t)
    body = re.sub(r"(?is)<(script|style|nav|footer|head)[^>]*>.*?</\1>", " ", t)
    txt = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", body))
    txt = re.sub(r"[ \t]+", " ", txt); txt = re.sub(r"\n\s*\n+", "\n", txt)
    print("=" * 100)
    print("URL: %s -> %s  (%d bytes html)" % (url, code, len(t)))
    print(txt[:n])
    print("--- iframes ---", re.findall(r"<iframe[^>]*>", t)[:5])


show("https://www.in.gov/iara/services-for-public/search-archives-holdings/vital-records",
     "iara_vitalrecords.html")
time.sleep(1)
show("https://www.in.gov/iara/services-for-public/search-archives-holdings/external-resource-guide",
     "iara_external.html", n=9000)
