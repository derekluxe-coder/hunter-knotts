import html, os, re, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
B = "https://digital.statelib.lib.in.us/legacy/search.aspx"
ROOT = "https://digital.statelib.lib.in.us/legacy/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": B})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def names(idx, term):
    url = "%s?index=%d&search=%s&results=1" % (B, idx, urllib.parse.quote(term))
    t = get(url)
    open(os.path.join(OUT, "legacy_n%d_%s.html" % (idx, re.sub(r"\W+", "_", term)[:26])), "w",
         encoding="utf-8").write(t)
    hits = []
    for m in re.finditer(r'<a href="([^"]*(?:record|detail|view)[^"]*)"[^>]*>([^<]+)</a>', t, re.I):
        hits.append((html.unescape(m.group(1)), html.unescape(m.group(2)).strip()))
    if not hits:
        # fall back: all anchors inside the results table area
        i = t.find("Name")
        seg = t[i:] if i != -1 else t
        for m in re.finditer(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', seg):
            h, lbl = html.unescape(m.group(1)), html.unescape(m.group(2)).strip()
            if "," in lbl and "aspx" in h.lower() and "index=" not in h:
                hits.append((h, lbl))
    x = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
    tm = re.search(r"of\s+([\d,]+)\s*(?:results|records)?", x)
    return url, hits, t


if __name__ == "__main__":
    for spec in sys.argv[1:]:
        idx, term = spec.split(":", 1)
        idx = int(idx)
        try:
            url, hits, t = names(idx, term)
        except Exception as e:
            print("### idx=%d %r ERROR %r" % (idx, term, e)); continue
        print("### idx=%d term=%r  -> %d name links" % (idx, term, len(hits)))
        print("    " + url)
        for h, lbl in hits[:60]:
            print("      %-40s %s" % (lbl[:40], urllib.parse.urljoin(ROOT, h)))
        print()
        time.sleep(3)
