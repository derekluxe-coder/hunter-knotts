import html, http.cookiejar, os, re, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
B = "https://digital.statelib.lib.in.us/legacy/search.aspx"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"

IDX = {1: "Indiana Biography Index", 2: "IN Marriages 1958-2022", 3: "IN Marriages Through 1850",
       4: "IN Newspaper Indexes", 5: "Indpls Comm News Death Index", 9: "VINE Birth",
       10: "VINE Cemetery", 11: "VINE Death", 13: "VINE Marriage", 15: "VINE Mortality",
       16: "VINE Obituary"}

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", UA)]


def hidden(t):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', t):
        tag = m.group(0)
        n = re.search(r'name="([^"]+)"', tag); v = re.search(r'value="([^"]*)"', tag)
        if n:
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return d


def rows_of(t):
    out = []
    for m in re.finditer(r"Select\$(\d+)&#39;\)\">([^<]+)</a>", t):
        out.append((int(m.group(1)), html.unescape(m.group(2)).strip()))
    return out


def txt(t):
    b = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    x = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", b))
    x = re.sub(r"[ \t]+", " ", x)
    return re.sub(r"\n\s*\n+", "\n", x)


def listing(idx, term):
    url = "%s?index=%d&search=%s&results=1" % (B, idx, urllib.parse.quote(term))
    t = op.open(urllib.request.Request(url, headers={"Referer": B}), timeout=120).read().decode("utf-8", "replace")
    return url, t, rows_of(t)


def detail(idx, term, url, page_html, n):
    f = hidden(page_html)
    f["__EVENTTARGET"] = "ctl00$ctl00$BodyHolder$BodyHolder$IndexGrid"
    f["__EVENTARGUMENT"] = "Select$%d" % n
    f["ctl00$ctl00$BodyHolder$BotBox"] = ""
    req = urllib.request.Request(url, data=urllib.parse.urlencode(f).encode(),
                                 headers={"Content-Type": "application/x-www-form-urlencoded",
                                          "Referer": url})
    t = op.open(req, timeout=120).read().decode("utf-8", "replace")
    return t


if __name__ == "__main__":
    for spec in sys.argv[1:]:
        idx, term = spec.split(":", 1); idx = int(idx)
        try:
            url, t, rs = listing(idx, term)
        except Exception as e:
            print("### idx=%d %-14r ERROR %r" % (idx, term, e)); continue
        print("### idx=%-3d %-28s term=%-14r  names=%d" % (idx, IDX.get(idx, "?"), term, len(rs)))
        print("    " + url)
        for n, lbl in rs:
            print("      [%d] %s" % (n, lbl))
        # pull details for up to 12
        for n, lbl in rs[:12]:
            try:
                dt = detail(idx, term, url, t, n)
            except Exception as e:
                print("      DETAIL[%d] ERROR %r" % (n, e)); continue
            x = txt(dt)
            i = x.find("About the Index")
            j = x.find("Indiana Legacy Resources")
            seg = x[i:j] if i != -1 and j > i else x[:3000]
            seg = "\n".join(l.strip() for l in seg.split("\n") if l.strip())
            print("      ---- DETAIL [%d] %s ----" % (n, lbl))
            print("\n".join("        " + l for l in seg.split("\n")[:45]))
            time.sleep(2)
        print()
        time.sleep(3)
