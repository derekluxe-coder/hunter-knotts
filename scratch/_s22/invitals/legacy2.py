import html, json, os, re, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
B = "https://digital.statelib.lib.in.us/legacy/search.aspx"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": B})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def cells(row):
    return [html.unescape(re.sub(r"(?s)<[^>]+>", " ", c)).strip()
            for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", row)]


def index_map(term="smith"):
    t = get("%s?index=0&search=%s&results=1" % (B, urllib.parse.quote(term)))
    m = {}
    for a in re.finditer(r'<a href="search\.aspx\?index=(\d+)&amp;search=[^"]*">([^<]+)</a></td><td class="alignright">([\d,]+)</td>', t):
        m[int(a.group(1))] = (html.unescape(a.group(2)), a.group(3))
    return m


def query(idx, term, save=None):
    url = "%s?index=%d&search=%s&results=1" % (B, idx, urllib.parse.quote(term))
    t = get(url)
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(t)
    rows = re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t)
    tables = [cells(r) for r in rows]
    tot = None
    mm = re.search(r"([\d,]+)\s+(?:total\s+)?(?:results|records)", html.unescape(re.sub(r"(?s)<[^>]+>", " ", t)), re.I)
    if mm:
        tot = mm.group(1)
    return url, tot, tables, t


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "map":
        for k, v in sorted(index_map().items()):
            print("  index=%-3d %-62s (count for control term 'smith': %s)" % (k, v[0], v[1]))
    else:
        idx = int(sys.argv[1]); term = sys.argv[2]
        url, tot, tables, raw = query(idx, term, save="legacy_i%d_%s.html" % (idx, re.sub(r"\W+", "_", term)[:30]))
        print("URL: " + url)
        print("reported total: %s" % tot)
        for row in tables:
            row = [c for c in row if c]
            if row:
                print("   " + " | ".join(row)[:400])
