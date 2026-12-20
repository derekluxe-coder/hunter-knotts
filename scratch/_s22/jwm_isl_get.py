import urllib.request, urllib.parse, os, re, html, time, sys

OUT = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(OUT, "nb1875")
os.makedirs(NB, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}


def url_for(search, page=1, limit=100, index=4, exact=""):
    p = {"index": str(index), "search": search, "results": "1",
         "limit": str(limit), "page": str(page)}
    if exact:
        p["exact"] = "true"
    return "https://digital.statelib.lib.in.us/legacy/search.aspx?" + urllib.parse.urlencode(p)


def get(u, timeout=120, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(u, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
            time.sleep(4)
    raise last


def rows_of(s):
    out = []
    for tm in re.finditer(r"<tr[^>]*>(.*?)</tr>", s, re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tm.group(1), re.S | re.I)
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in cells]
        cells = [c for c in cells if c]
        if len(cells) >= 4 and cells[0] != "Subject":
            out.append(cells)
    return out


def totals(s):
    m = re.search(r'CurrentTotalResults"\s*value="(\d+)"', s)
    mp = re.search(r'CurrentTotalPages"\s*value="(\d+)"', s)
    return (int(m.group(1)) if m else None), (int(mp.group(1)) if mp else None)


def harvest(search, tag, limit=100, maxpages=30, index=4):
    allrows, tot, pages = [], None, None
    u0 = url_for(search, 1, limit, index)
    for pg in range(1, maxpages + 1):
        u = url_for(search, pg, limit, index)
        s = get(u)
        if tot is None:
            tot, pages = totals(s)
            print("== %-28s total=%s pages=%s" % (tag, tot, pages))
            print("   URL: %s" % u0)
        allrows += rows_of(s)
        if pages is None or pg >= pages:
            break
        time.sleep(1.5)
    seen, ded = set(), []
    for r in allrows:
        k = " | ".join(r)
        if k not in seen:
            seen.add(k)
            ded.append(r)
    fn = os.path.join(NB, "isl_%s.txt" % tag)
    with open(fn, "w", encoding="utf-8") as f:
        f.write("SOURCE: %s\nQUERY: %s\nTOTAL REPORTED: %s\n\n" % (u0, search, tot))
        for r in ded:
            f.write(" | ".join(r) + "\n")
    print("   collected=%d  saved-> %s" % (len(ded), fn))
    return tot, ded, u0
